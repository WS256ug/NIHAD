from io import StringIO
from unittest.mock import patch

from django.contrib.admin.models import LogEntry
from django.core.management import call_command, CommandError

from apps.academics.models import GradingScheme, GradeRule, DivisionRule
from apps.academics.services import set_assessment_status
from apps.reports.models import StudentReport
from apps.reports.services import begin_correction, generate_reports, teacher_comment
from tests.test_reports import ReportTestCase


class EnableAggregationTests(ReportTestCase):
    def setUp(self):
        super().setUp()
        self.scheme.aggregate_mode = 'none'
        self.scheme.save()
        self.report = teacher_comment(self.generated(), 'Good progress.', self.teacher.user)
        self.target = GradingScheme.objects.create(section=self.primary, name='With divisions', aggregate_mode='all', is_active=True)
        for rule in self.scheme.rules.all():
            GradeRule.objects.create(scheme=self.target, label=rule.label, minimum=rule.minimum, maximum=rule.maximum, points=rule.points)
        DivisionRule.objects.create(scheme=self.target, label='I', minimum=1, maximum=4)

    def run_command(self, **changes):
        options = dict(assessment=self.assessment.pk, expected_scheme=self.scheme.pk,
                       target_scheme=self.target.pk, actor=self.actor.username,
                       reason='Enable configured divisions.', stdout=StringIO())
        options.update(changes)
        call_command('enable_report_aggregation', **options)
        return options['stdout'].getvalue()

    def test_preview_and_apply_then_regenerate_preserve_history(self):
        old_snapshot = self.report.snapshot.copy()
        marks = list(self.assessment.marks.values())
        logs = LogEntry.objects.count()
        self.assertIn('aggregate 1, division I', self.run_command())
        self.assertEqual(StudentReport.objects.count(), 1)
        self.assertEqual(LogEntry.objects.count(), logs)
        self.assessment.refresh_from_db()
        self.assertEqual(self.assessment.status, 'closed')
        self.assertEqual(self.assessment.grading_scheme_id, self.scheme.pk)
        self.run_command(apply=True)
        self.report.refresh_from_db()
        self.assertFalse(self.report.is_current)
        self.assertEqual(self.report.snapshot, old_snapshot)
        self.assertEqual(self.report.teacher_comment, 'Good progress.')
        self.assertEqual(self.report.status, 'review')
        self.assertEqual(list(self.assessment.marks.values()), marks)
        self.assessment.refresh_from_db()
        self.assertEqual(self.assessment.grading_scheme_id, self.target.pk)
        self.assessment = set_assessment_status(self.assessment, 'closed', self.actor)
        new = generate_reports(self.assessment, self.actor)[0]
        self.assertEqual((new.previous_id, new.version, new.status), (self.report.pk, 2, 'draft'))
        self.assertEqual((new.snapshot['aggregate'], new.snapshot['division']), (1, 'I'))
        with self.assertRaises(CommandError):
            self.run_command(apply=True)

    def test_guards_and_transaction_rollback(self):
        for changes in ({'actor': self.teacher.user.username}, {'expected_scheme': 999999}, {'reason': ''}):
            with self.assertRaises(CommandError):
                self.run_command(apply=True, **changes)
        with patch('apps.academics.management.commands.enable_report_aggregation.LogEntry.objects.create', side_effect=ValueError('audit failed')):
            with self.assertRaises(ValueError):
                self.run_command(apply=True)
        self.assertEqual(StudentReport.objects.count(), 1)
        self.report.refresh_from_db()
        self.assertTrue(self.report.is_current)
        self.assessment.refresh_from_db()
        self.assertEqual(self.assessment.grading_scheme_id, self.scheme.pk)

    def test_changed_bands_and_missing_divisions_rejected(self):
        rule = self.target.rules.first()
        rule.label = 'Changed'
        rule.save()
        with self.assertRaisesMessage(CommandError, 'bands or points differ'):
            self.run_command()
        self.target.divisions.all().delete()
        with self.assertRaisesMessage(CommandError, 'with aggregation and divisions'):
            self.run_command()

    def test_resume_empty_correction_preserves_drafts_and_closed_state(self):
        begin_correction(self.assessment, 'Previously opened correction.', self.actor)
        self.assessment.refresh_from_db()
        self.assessment = set_assessment_status(self.assessment, 'closed', self.actor)
        before = list(StudentReport.objects.order_by('pk').values())
        logs = LogEntry.objects.count()
        self.assertIn('reuse existing draft correction revisions', self.run_command())
        self.assertEqual(LogEntry.objects.count(), logs)
        self.assessment.refresh_from_db()
        self.assertEqual(self.assessment.grading_scheme_id, self.scheme.pk)
        with patch('apps.academics.management.commands.enable_report_aggregation.LogEntry.objects.create', side_effect=ValueError('audit failed')):
            with self.assertRaises(ValueError):
                self.run_command(apply=True)
        self.assessment.refresh_from_db()
        self.assertEqual(self.assessment.grading_scheme_id, self.scheme.pk)
        self.run_command(apply=True)
        self.assertEqual(list(StudentReport.objects.order_by('pk').values()), before)
        self.assessment.refresh_from_db()
        self.assertEqual(self.assessment.status, 'closed')
        self.assertEqual(self.assessment.grading_scheme_id, self.target.pk)
        new = generate_reports(self.assessment, self.actor)[0]
        self.assertEqual((new.version, new.previous_id, new.snapshot['division']), (2, self.report.pk, 'I'))
        self.assertEqual(StudentReport.objects.count(), 2)

    def test_empty_noncorrection_report_rejected(self):
        StudentReport.objects.filter(pk=self.report.pk).update(snapshot={}, status='draft')
        with self.assertRaisesMessage(CommandError, 'valid draft correction revisions'):
            self.run_command(apply=True)
