from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.db.models import Q
from django.utils import timezone
from apps.accounts.models import User
from apps.accounts.permissions import has_role
from apps.academics.grading import calculate_results, competition_positions
from apps.academics.models import Assessment, TeachingAssignment
from apps.academics.permissions import assessment_enrollments
from apps.academics.services import require_manager
from apps.schools.services import lock_school, write_record
from .models import StudentReport
from .permissions import can_comment
from .comments import suggest_headteacher_comment
from .grading_key import grading_key_snapshot


def expected_subjects(assessment, enrollment):
    # Include historical assignments so deactivating an assignment cannot hide a missing result.
    return set(TeachingAssignment.objects.filter(academic_year_id=enrollment.academic_year_id, academic_class_id=enrollment.academic_class_id, subject__report_group=assessment.report_group).filter(Q(term__isnull=True) | Q(term_id=assessment.term_id)).filter(Q(stream__isnull=True) | Q(stream_id=enrollment.stream_id)).values_list('subject_id', flat=True))


@transaction.atomic
def generate_reports(assessment, actor):
    require_manager(actor)
    school = lock_school()
    assessment = Assessment.objects.select_for_update().get(pk=assessment.pk)
    if assessment.status != 'closed':
        raise ValidationError('Close marks entry before generating reports.')
    if assessment.requires_mark_review or assessment.two_exam_sets or assessment.nursery_progress:
        from apps.academics.mark_sheets import require_approved_sheets
        require_approved_sheets(assessment)
    if not assessment.grading_scheme_id:
        from apps.academics.section_grades import assessment_grades
        assessment.grading_scheme = assessment_grades(assessment.academic_class.section, actor)
        assessment = write_record(assessment, actor, 'Automatically selected section grades.', update_fields=['grading_scheme'])
    if assessment.reports.filter(is_current=True).exclude(status='draft').exists():
        raise ValidationError('Reports are under review or published. Use the assessment correction workflow.')
    enrollments = list(assessment_enrollments(assessment, actor))
    if not enrollments:
        raise ValidationError('There are no eligible students for this assessment.')
    results = {}
    for enrollment in enrollments:
        marks = list(assessment.marks.filter(enrollment=enrollment).select_related('subject', 'level'))
        expected = expected_subjects(assessment, enrollment)
        if assessment.two_exam_sets:
            from apps.academics.exam_sets import combined_results
            results[enrollment.pk] = combined_results(assessment, marks, expected)
            continue
        if any(mark.exam_set_id for mark in marks):
            raise ValidationError('Single assessments cannot include exam-set marks.')
        if not expected or {mark.subject_id for mark in marks} != expected:
            raise ValidationError(f'Complete all assigned subject marks for {enrollment.student.student_id} before generating reports.')
        results[enrollment.pk] = calculate_results(assessment.grading_scheme, marks, assessment.maximum_score)
    rank = school.enable_ranking and assessment.grading_scheme.mode == 'numeric'
    positions = competition_positions(results) if rank else {}
    from apps.schools.models import Term
    next_term = Term.objects.filter(academic_year__school=school, start_date__gt=assessment.term.end_date).order_by('start_date').first()
    final_term = not Term.objects.filter(academic_year=assessment.term.academic_year, start_date__gt=assessment.term.start_date).exists()
    reports = []
    grading_key = grading_key_snapshot(assessment.grading_scheme)
    for enrollment in enrollments:
        result = results[enrollment.pk]
        snapshot = {
            'nursery_progress': assessment.nursery_progress,
            'schema_version': 1, 'school': school.name, 'motto': school.motto,
            'school_address': school.address, 'school_phone': school.phone,
            'gender': enrollment.student.get_gender_display(), 'date_of_birth': enrollment.student.date_of_birth.isoformat(),
            'school_email': school.email, 'school_website': school.website,
            'next_term_start': next_term.start_date.isoformat() if next_term else None,
            'student': enrollment.student.full_name, 'registration_number': enrollment.student.student_id,
            'section': enrollment.section.name, 'class': enrollment.academic_class.name,
            'stream': enrollment.stream.name if enrollment.stream_id else '',
            'year': assessment.term.academic_year.name, 'term': assessment.term.name,
            'assessment': assessment.report_title, 'date': assessment.date.isoformat(),
            'report_group': assessment.report_group,
            'maximum_score': str(assessment.maximum_score), 'generated_at': timezone.now().isoformat(),
            'position': positions.get(enrollment.pk), 'cohort_size': len(positions) if rank else None,
            **result,
            'grading_key': grading_key,
        }
        if final_term:
            decision = enrollment.promotion_decisions.filter(selected=True, batch__status='confirmed').order_by('-batch__confirmed_at').first()
            if decision:
                snapshot['promotion_decision'] = decision.snapshot.get('decision') or decision.get_decision_display()
        report = assessment.reports.filter(enrollment=enrollment, is_current=True).first() or StudentReport(assessment=assessment, enrollment=enrollment)
        report.snapshot = snapshot
        suggestion = suggest_headteacher_comment(snapshot, school, assessment_id=assessment.pk, enrollment_id=enrollment.pk)
        report.teacher_comment = suggestion['comment'] if suggestion else ''
        report.headteacher_comment = suggestion['comment'] if suggestion else ''
        if suggestion:
            report.snapshot['teacher_comment_suggestion'] = suggestion.copy()
            report.snapshot['headteacher_comment_suggestion'] = suggestion
        if assessment.nursery_progress:
            report.teacher_comment = ''
            report.status = 'review'
            report.snapshot.pop('teacher_comment_suggestion', None)
        reports.append(write_record(report, actor, 'Generated report snapshot from completed marks.'))
    return reports


def current_report(report):
    report = StudentReport.objects.select_for_update().get(pk=report.pk)
    if not report.is_current:
        raise ValidationError('This report has a newer revision. Open the current report.')
    if report.assessment.status != 'closed':
        raise ValidationError('Close the assessment before continuing report review.')
    return report


@transaction.atomic
def teacher_comment(report, comment, actor):
    school = lock_school()
    report = current_report(report)
    if not can_comment(actor, report):
        raise PermissionDenied
    if not comment.strip():
        comment = report.teacher_comment
        if not comment:
            suggestion = suggest_headteacher_comment(report.snapshot, school, assessment_id=report.assessment_id, enrollment_id=report.enrollment_id)
            if suggestion:
                comment = suggestion['comment']
                report.snapshot = {**report.snapshot, 'teacher_comment_suggestion': suggestion}
    report.snapshot = {**report.snapshot, 'teacher_name': actor.get_full_name() or actor.username, 'teacher_comment_date': timezone.localdate().isoformat()}
    report.teacher_comment = comment.strip()
    report.status = 'review'
    return write_record(report, actor, 'Submitted class-teacher comment for headteacher review.')


@transaction.atomic
def review_report(report, comment, approve, actor, *, headteacher_name=None):
    if not has_role(actor, User.Role.HEADTEACHER, User.Role.DOS):
        raise PermissionDenied
    school = lock_school()
    report = current_report(report)
    if report.status == 'review' and approve and not comment.strip():
        comment = report.headteacher_comment
        if not comment:
            suggestion = suggest_headteacher_comment(report.snapshot, school, assessment_id=report.assessment_id, enrollment_id=report.enrollment_id)
            if suggestion:
                comment = suggestion['comment']
                report.snapshot = {**report.snapshot, 'headteacher_comment_suggestion': suggestion}
    if report.status != 'review' or not comment.strip():
        raise ValidationError('Review requires a submitted report and a headteacher comment.')
    report.snapshot = {**report.snapshot, 'headteacher_name': headteacher_name or actor.get_full_name() or actor.username, 'headteacher_comment_date': timezone.localdate().isoformat()}
    report.headteacher_comment = comment.strip()
    report.status = 'approved' if approve else 'draft'
    if not approve and report.snapshot.get('nursery_progress'):
        raise ValidationError('Use the assessment correction workflow to return nursery observations for correction.')
    return write_record(report, actor, 'Approved report.' if approve else 'Returned report for correction.')


@transaction.atomic
def publish_report(report, actor):
    require_manager(actor)
    lock_school()
    report = current_report(report)
    if report.status != 'approved':
        raise ValidationError('Only an approved report can be published.')
    report.status = 'published'
    report.published_at = timezone.now()
    return write_record(report, actor, 'Published approved report.')


@transaction.atomic
def begin_correction(assessment, reason, actor):
    require_manager(actor)
    lock_school()
    assessment = Assessment.objects.select_for_update().get(pk=assessment.pk)
    reports = list(assessment.reports.filter(is_current=True))
    if assessment.status != 'closed' or not reports or not reason.strip():
        raise ValidationError('A closed assessment, existing reports and a correction reason are required.')
    for previous in reports:
        previous.is_current = False
        write_record(previous, actor, 'Opened a new correction revision.', update_fields=['is_current'])
        write_record(StudentReport(assessment=assessment, enrollment=previous.enrollment, version=previous.version + 1, previous=previous, correction_reason=reason.strip()), actor, 'Created report correction revision.')
    assessment.status = 'open'
    write_record(assessment, actor, 'Reopened assessment for an audited report correction.', update_fields=['status'])
    from apps.academics.mark_sheets import return_sheets_for_correction
    return_sheets_for_correction(assessment, reason.strip(), actor)
    return assessment
