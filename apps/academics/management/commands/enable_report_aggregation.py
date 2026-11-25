"""Enable aggregation through the existing versioned report correction workflow."""
from django.contrib.admin.models import CHANGE, LogEntry
from django.contrib.contenttypes.models import ContentType
from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from apps.accounts.models import User
from apps.accounts.permissions import has_role
from apps.academics.models import Assessment, GradingScheme
from apps.schools.services import lock_school
from apps.reports.services import begin_correction, expected_subjects
from apps.academics.grading import calculate_results
from apps.academics.exam_sets import combined_results


class Command(BaseCommand):
    help = 'Preview or open report corrections using an aggregation-enabled grading version.'

    def add_arguments(self, parser):
        for name in ('assessment', 'expected-scheme', 'target-scheme'):
            parser.add_argument('--' + name, type=int, required=True)
        parser.add_argument('--actor', required=True)
        parser.add_argument('--reason', required=True)
        parser.add_argument('--apply', action='store_true')

    @transaction.atomic
    def handle(self, *args, **options):
        try:
            self.correct(options)
        except ValidationError as exc:
            raise CommandError(str(exc)) from exc

    def correct(self, options):
        actor = User.objects.filter(username=options['actor']).first()
        if not actor or not has_role(actor, User.Role.SCHOOL_ADMIN):
            raise CommandError('An active school administrator is required.')
        school = lock_school()
        assessment = Assessment.objects.select_for_update().filter(
            pk=options['assessment'], academic_class__section__school=school).first()
        if not assessment or assessment.status != 'closed':
            raise CommandError('Choose a closed assessment in this school.')
        if assessment.grading_scheme_id != options['expected_scheme']:
            raise CommandError('Expected scheme changed; inspect the assessment again.')
        source = assessment.grading_scheme
        target = GradingScheme.objects.select_for_update().filter(
            pk=options['target_scheme'], section=assessment.academic_class.section,
            mode='numeric', is_active=True, nursery_only=False).first()
        if not source or source.mode != 'numeric' or source.aggregate_mode != 'none':
            raise CommandError('This command only enables previously disabled numeric aggregation.')
        if not target or target.aggregate_mode == 'none' or not target.divisions.exists():
            raise CommandError('Choose an active same-section scheme with aggregation and divisions.')
        target.validate_configuration()
        fields = ('label', 'minimum', 'maximum', 'points')
        if list(source.rules.order_by('minimum').values(*fields)) != list(target.rules.order_by('minimum').values(*fields)):
            raise CommandError('Grade bands or points differ. This correction must preserve subject grades.')
        reason = options['reason'].strip()
        if not reason or len(reason) > 2000:
            raise CommandError('Provide a correction reason of 1 to 2000 characters.')
        reports = list(assessment.reports.filter(is_current=True).select_related('enrollment', 'previous'))
        resume = bool(reports) and all(not r.snapshot for r in reports)
        if resume:
            for report in reports:
                previous = report.previous
                if (report.status != 'draft' or not report.correction_reason.strip()
                        or report.teacher_comment or report.headteacher_comment or report.published_at
                        or not previous or not previous.snapshot or previous.is_current
                        or previous.assessment_id != assessment.pk
                        or previous.enrollment_id != report.enrollment_id
                        or report.version != previous.version + 1):
                    raise CommandError('Empty reports must be valid draft correction revisions with preserved previous snapshots.')
        elif not reports or any(not r.snapshot for r in reports):
            raise CommandError('Requires completed reports or a complete set of empty draft correction revisions; mixed states need review.')
        action = 'reuse existing draft correction revisions' if resume else 'create new revisions'
        self.stdout.write(f'Assessment {assessment.pk}: scheme {source.pk} -> {target.pk}; {len(reports)} reports: {action}.')
        assessment.grading_scheme = target
        for report in reports:
            marks = list(assessment.marks.filter(enrollment=report.enrollment).select_related('subject', 'level'))
            expected = expected_subjects(assessment, report.enrollment)
            if assessment.two_exam_sets:
                result = combined_results(assessment, marks, expected)
            else:
                if not expected or {m.subject_id for m in marks} != expected or any(m.exam_set_id for m in marks):
                    raise CommandError('Complete the expected subject marks before correcting reports.')
                result = calculate_results(target, marks, assessment.maximum_score)
            if result['aggregate'] is not None and result['division'] == 'Unclassified':
                raise CommandError(f'Report {report.pk}: aggregate has no matching division; review the ranges.')
            self.stdout.write(f'Report {report.pk}: aggregate {result["aggregate"]}, division {result["division"]}')
        # Existing workflow archives snapshots and returns sheets for staff review.
        if not resume:
            begin_correction(assessment, reason, actor)
        Assessment.objects.filter(pk=assessment.pk).update(
            grading_scheme=target, updated_by=actor, updated_at=timezone.now())
        LogEntry.objects.create(
            user=actor, content_type=ContentType.objects.get_for_model(assessment),
            object_id=str(assessment.pk), object_repr=str(assessment)[:200], action_flag=CHANGE,
            change_message=f'Enabled report aggregation: scheme {source.pk} -> {target.pk}; {action}. {reason}')
        if not options['apply']:
            transaction.set_rollback(True)
            self.stdout.write('PREVIEW ONLY: no changes saved.')
        elif resume:
            self.stdout.write('Applied. Existing correction drafts reused; assessment remains closed. Generate reports, then review comments and approve. Existing sheet review requirements still apply.')
        else:
            self.stdout.write('Applied. Previous reports preserved; marks unchanged. Resubmit/review returned sheets, close the assessment, generate reports, then review comments and approve.')
