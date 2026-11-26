from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from apps.accounts.models import User
from apps.accounts.permissions import has_role
from apps.reports.models import StudentReport
from apps.reports.services import publish_report, review_report
from apps.schools.services import lock_school


class Command(BaseCommand):
    help = "Preview or publish all current reports awaiting headteacher review or already approved."

    def add_arguments(self, parser):
        parser.add_argument("--actor", required=True, help="Active DoS or Super Admin username for the audit log.")
        parser.add_argument("--headteacher-name", help="Name displayed on newly approved reports.")
        parser.add_argument("--apply", action="store_true", help="Commit approval and publication.")

    @transaction.atomic
    def handle(self, *args, **options):
        actor = User.objects.filter(username=options["actor"]).first()
        if actor is None or not has_role(actor, User.Role.DOS):
            raise CommandError("Use an active DoS or Super Admin username.")

        if options["apply"]:
            lock_school()
        statuses = StudentReport.Status
        candidates = StudentReport.objects.filter(
            is_current=True, status__in=[statuses.REVIEW, statuses.APPROVED],
        ).order_by("pk")
        blocked = candidates.exclude(assessment__status="closed").count()
        eligible = candidates.filter(assessment__status="closed")
        pending = list(eligible.filter(status=statuses.REVIEW))
        approved = list(eligible.filter(status=statuses.APPROVED))
        self.stdout.write(f"Awaiting headteacher review: {len(pending)}. Already approved: {len(approved)}.")
        if blocked:
            raise CommandError(f"{blocked} candidate reports have assessments that are not closed.")
        if not options["apply"]:
            self.stdout.write("Preview only. Add --apply to publish.")
            return

        headteacher_name = (options["headteacher_name"] or "").strip()
        for report in pending:
            try:
                reviewed = review_report(
                    report, comment="", approve=True, actor=actor, headteacher_name=headteacher_name,
                )
                publish_report(reviewed, actor)
            except ValidationError as error:
                raise CommandError(f"Report {report.pk}: {' '.join(error.messages)}") from error
        for report in approved:
            try:
                publish_report(report, actor)
            except ValidationError as error:
                raise CommandError(f"Report {report.pk}: {' '.join(error.messages)}") from error
        self.stdout.write(self.style.SUCCESS(
            f"Published {len(pending)} reports after approval and {len(approved)} previously approved reports."
        ))
