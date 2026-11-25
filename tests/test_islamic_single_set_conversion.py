from io import StringIO
from unittest.mock import patch

from django.contrib.admin.models import LogEntry
from django.core.exceptions import ValidationError
from django.core.management import call_command, CommandError

from apps.academics.models import Assessment, AssessmentType, Mark, MarkSubmission
from apps.academics.services import configure_exam_sets, set_assessment_status
from apps.academics.mark_sheets import sheet_snapshot
from apps.reports.services import generate_reports
from apps.reports.models import StudentReport
from tests.test_reports import ReportTestCase


class IslamicSingleSetTests(ReportTestCase):
    def setUp(self):
        super().setUp()
        self.student.religion = 'Moslem'
        self.student.save()
        self.enrollment.programme = 'islamic'
        self.enrollment.save()
        self.subject.report_group = 'islamic'
        self.subject.save()
        self.assignment.refresh_from_db()
        self.assessment.report_group = 'islamic'
        self.assessment.two_exam_sets = True
        self.assessment.save()
        configure_exam_sets(self.assessment, self.actor)
        self.one, self.two = self.assessment.exam_sets.all()
        self.mark_record = Mark.objects.create(assessment=self.assessment, exam_set=self.one,
            enrollment=self.enrollment, subject=self.subject, teaching_assignment=self.assignment, score='79')
        self.sheet = MarkSubmission.objects.create(assessment=self.assessment, exam_set=self.one,
            assignment=self.assignment, status='approved', snapshot=[{'original': 'reviewed'}])

    def run_conversion(self, **changes):
        options = dict(assessments=[self.assessment.pk], actor=self.actor.username,
            reason='Islamic exams use one set.', stdout=StringIO())
        options.update(changes)
        call_command('convert_islamic_single_set', **options)
        return options['stdout'].getvalue()

    def test_preview_then_apply_preserves_scores_and_requires_review(self):
        before = list(Mark.objects.values())
        logs = LogEntry.objects.count()
        self.assertIn('PREVIEW ONLY', self.run_conversion())
        self.assertEqual(list(Mark.objects.values()), before)
        self.assertEqual(LogEntry.objects.count(), logs)
        self.run_conversion(apply=True)
        self.assessment.refresh_from_db()
        self.mark_record.refresh_from_db()
        self.sheet.refresh_from_db()
        self.assertFalse(self.assessment.two_exam_sets)
        self.assertTrue(self.assessment.requires_mark_review)
        self.assertEqual(self.mark_record.score, 79)
        self.assertIsNone(self.mark_record.exam_set_id)
        self.assertEqual(self.mark_record.revision, 2)
        self.assertEqual(self.sheet.status, 'returned')
        self.assertIsNone(self.sheet.exam_set_id)
        with self.assertRaises(ValidationError):
            set_assessment_status(self.assessment, 'closed', self.actor)
        self.sheet.status = 'approved'
        self.sheet.snapshot = sheet_snapshot(self.assessment, self.assignment)
        self.sheet.save()
        self.assessment = set_assessment_status(self.assessment, 'closed', self.actor)
        report = generate_reports(self.assessment, self.actor)[0]
        self.assertEqual(float(report.snapshot['subjects'][0]['score']), 79)
        self.assertNotIn('exam_sets', report.snapshot)
        with self.assertRaises(CommandError):
            self.run_conversion(apply=True)

    def test_set_two_or_existing_reports_block_conversion(self):
        mark = Mark.objects.create(assessment=self.assessment, exam_set=self.two,
            enrollment=self.enrollment, subject=self.subject, teaching_assignment=self.assignment, score=0)
        with self.assertRaisesMessage(CommandError, 'outside Set One'):
            self.run_conversion(apply=True)
        mark.delete()
        StudentReport.objects.create(assessment=self.assessment, enrollment=self.enrollment)
        with self.assertRaisesMessage(CommandError, 'existing reports'):
            self.run_conversion(apply=True)

    def test_batch_failure_and_audit_failure_rollback(self):
        kind = AssessmentType.objects.create(school=self.school, name='Other exam')
        other = Assessment.objects.create(assessment_type=kind, term=self.term,
            academic_class=self.academic_class, date=self.assessment.date, status='open')
        with self.assertRaises(CommandError):
            self.run_conversion(assessments=[self.assessment.pk, other.pk], apply=True)
        self.mark_record.refresh_from_db()
        self.assertEqual(self.mark_record.exam_set_id, self.one.pk)
        original = LogEntry.objects.create
        def fail_assessment(**kwargs):
            if kwargs['content_type'].model == 'assessment':
                raise ValueError('audit failed')
            return original(**kwargs)
        with patch('apps.academics.management.commands.convert_islamic_single_set.LogEntry.objects.create', side_effect=fail_assessment):
            with self.assertRaises(ValueError):
                self.run_conversion(apply=True)
        self.assessment.refresh_from_db()
        self.assertTrue(self.assessment.two_exam_sets)
        self.sheet.refresh_from_db()
        self.assertEqual(self.sheet.status, 'approved')

    def test_permissions_absence_and_set_two_sheets(self):
        with self.assertRaises(CommandError):
            self.run_conversion(actor=self.teacher.user.username, apply=True)
        sheet = MarkSubmission.objects.create(assessment=self.assessment, exam_set=self.two,
            assignment=self.assignment)
        with self.assertRaisesMessage(CommandError, 'sheets outside Set One'):
            self.run_conversion(apply=True)
        sheet.delete()
        self.mark_record.score = None
        self.mark_record.is_absent = True
        self.mark_record.save()
        self.run_conversion(apply=True)
        self.mark_record.refresh_from_db()
        self.assertTrue(self.mark_record.is_absent)
        self.assertIsNone(self.mark_record.score)
