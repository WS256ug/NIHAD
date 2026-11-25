"""Scoped, audited conversion of mistakenly configured Islamic assessments."""
import json

from django.contrib.admin.models import CHANGE, LogEntry
from django.contrib.contenttypes.models import ContentType
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.db.models import F
from django.utils import timezone

from apps.accounts.models import User
from apps.accounts.permissions import has_role
from apps.academics.models import Assessment
from apps.schools.services import lock_school


class Command(BaseCommand):
    help = 'Preview or convert open Islamic assessments from Set One to single-set marks.'

    def add_arguments(self, parser):
        parser.add_argument('--assessments', nargs='+', type=int, required=True)
        parser.add_argument('--actor', required=True)
        parser.add_argument('--reason', required=True)
        parser.add_argument('--apply', action='store_true')

    @transaction.atomic
    def handle(self, *args, **options):
        actor = User.objects.filter(username=options['actor']).first()
        if not actor or not has_role(actor, User.Role.SCHOOL_ADMIN):
            raise CommandError('An active school administrator is required.')
        reason = options['reason'].strip()
        if not reason or len(reason) > 2000:
            raise CommandError('Provide a reason of 1 to 2000 characters.')
        school = lock_school()
        ids = sorted(set(options['assessments']))
        assessments = list(Assessment.objects.select_for_update().filter(
            pk__in=ids, academic_class__section__school=school).order_by('pk'))
        if len(assessments) != len(ids):
            raise CommandError('One or more assessments do not belong to this school.')
        for assessment in assessments:
            prefix = f'Assessment {assessment.pk}'
            if assessment.report_group != 'islamic' or assessment.status != 'open' or not assessment.two_exam_sets:
                raise CommandError(f'{prefix}: requires an open, two-set Islamic Studies assessment.')
            if assessment.reports.exists() or assessment.nursery_progress:
                raise CommandError(f'{prefix}: existing reports or nursery progress prevent conversion.')
            sets = list(assessment.exam_sets.order_by('number'))
            if [s.number for s in sets] != [1, 2]:
                raise CommandError(f'{prefix}: expected exactly Set One and Set Two.')
            one, two = sets
            marks = assessment.marks
            sheets = assessment.mark_submissions
            if marks.exclude(exam_set=one).exists():
                raise CommandError(f'{prefix}: marks outside Set One exist (including Set Two); no conversion performed.')
            if sheets.exclude(exam_set=one).exists():
                raise CommandError(f'{prefix}: sheets outside Set One exist; inspect them before conversion.')
            if marks.filter(level__isnull=False).exists():
                raise CommandError(f'{prefix}: descriptive marks cannot be converted.')
            if assessment.grading_scheme_id and assessment.grading_scheme.mode != 'numeric':
                raise CommandError(f'{prefix}: numeric grading is required.')
            count, sheet_count = marks.count(), sheets.count()
            self.stdout.write(f'{prefix}: {assessment}; {count} Set One marks, {sheet_count} sheets. Single set: scores unchanged, count at 100%.')
            now = timezone.now()
            # Explicit audited exception to immutable set links; all writes and
            # all selected assessments commit together or roll back together.
            for mark in marks.select_for_update():
                self.audit(mark, actor, {'reason': reason, 'old_exam_set': one.pk,
                    'new_exam_set': None, 'score': str(mark.score) if mark.score is not None else None,
                    'is_absent': mark.is_absent, 'old_revision': mark.revision})
            marks.update(exam_set=None, revision=F('revision') + 1, updated_by=actor, updated_at=now)
            for sheet in sheets.select_for_update():
                self.audit(sheet, actor, {'reason': reason, 'old_exam_set': one.pk,
                    'new_exam_set': None, 'old_status': sheet.status, 'old_revision': sheet.revision,
                    'old_snapshot': sheet.snapshot, 'old_review_note': sheet.review_note})
            sheets.update(exam_set=None, status='returned', snapshot=[], revision=F('revision') + 1,
                reviewed_by=actor, reviewed_at=now, review_note=reason, updated_by=actor, updated_at=now)
            Assessment.objects.filter(pk=assessment.pk).update(two_exam_sets=False,
                requires_mark_review=True, updated_by=actor, updated_at=now)
            self.audit(assessment, actor, {'reason': reason, 'old_two_exam_sets': True,
                'new_two_exam_sets': False, 'old_set_one_weight': str(assessment.set_one_weight),
                'old_requires_mark_review': assessment.requires_mark_review,
                'new_requires_mark_review': True, 'retained_set_ids': [one.pk, two.pk],
                'marks_preserved': count, 'sheets_returned': sheet_count})
        if not options['apply']:
            transaction.set_rollback(True)
            self.stdout.write('PREVIEW ONLY: no changes saved for any assessment.')
        else:
            self.stdout.write('APPLIED: all selected assessments converted. Reload marks pages; complete, resubmit and approve single-set sheets before closing and generating reports.')

    def audit(self, record, actor, details):
        LogEntry.objects.create(user=actor, content_type=ContentType.objects.get_for_model(record),
            object_id=str(record.pk), object_repr=str(record)[:200], action_flag=CHANGE,
            change_message='Islamic single-set conversion: ' + json.dumps(details))
