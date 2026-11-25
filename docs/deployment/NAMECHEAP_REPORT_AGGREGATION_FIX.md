# Enable divisions on existing reports

Report 315 belongs to assessment 25, whose scheme 13 has aggregation `none`.
The hosted diagnostic confirmed scheme 23 has aggregation `all` and divisions
I (4–12), II (13–24), III (25–28), IV (29–32), U (33–36).

Upload/extract `output/namecheap-report-aggregation-fix.zip` into the application
root containing `manage.py`, preserving directories. This adds one management
command; no migrations, dependencies or restart are required. Activate the
cPanel application's virtual environment and load its production environment.

Replace `ADMIN_USERNAME` with the active School Admin/Super Admin username.
Preview first (no changes persist):

```sh
python manage.py enable_report_aggregation --assessment 25 --expected-scheme 13 --target-scheme 23 --actor ADMIN_USERNAME --reason "Enable configured Primary aggregates and divisions." --settings=config.settings.production
```

Review the assessment ID, number of affected reports and proposed aggregates and
divisions. The operation covers **all current reports in assessment 25**, not
only report 315. It rejects changed grade bands/points, incompatible sections,
inactive targets, missing divisions, unmatched aggregate ranges and stale retries.
Absent results remain without aggregate/division. A rejected preview changes nothing;
retain its output for diagnosis instead of bypassing a guard.

After a successful preview, take the normal database backup, pause academic
editing, and apply the same command with `--apply`:

```sh
python manage.py enable_report_aggregation --assessment 25 --expected-scheme 13 --target-scheme 23 --actor ADMIN_USERNAME --reason "Enable configured Primary aggregates and divisions." --settings=config.settings.production --apply
```

The transaction preserves old report snapshots/comments/statuses as prior
versions, creates new draft revisions, switches only assessment 25 to scheme 23,
reopens it, and returns submitted/approved marks sheets for review. Marks are
unchanged. New comments/approval are required; previous comments remain in history.
Published reports, if any, are superseded and their replacements must pass normal
approval/publication before becoming available to parents.

In the website:

If corrections were already opened and all current reports are empty draft
revisions linked to preserved previous reports, the updated command reuses them.
It keeps the assessment closed and does not return sheets again or create a
third version. The preview explicitly says `reuse existing draft correction
revisions`. After applying in this case, go directly to **Generate reports**;
normal sheet approval checks remain enforced. Mixed empty/generated reports or
empty drafts without valid correction history are rejected.

For the confirmed hosted state, reports 492–496 are the empty version-2 revisions
of reports 315–319. Re-upload this updated package before retrying the preview.

1. Open assessment 25 and resubmit the returned marks sheets (both sets for End-Term).
2. Have the authorized reviewer approve the sheets, then close the assessment.
3. Select **Generate reports**. Open the new revisions from the report list;
   report 315 remains the old version and will not change.
4. Verify aggregate/division, enter/review comments, approve and publish normally.

For NBS-0037, the supplied grades C6/C3/C6/C4 give aggregate 19 and Division II
under the confirmed rules. The preview must confirm this before applying.

Do not use `correct_assessment_grades` for this operation: it intentionally
rejects assessments that already have reports. Do not directly edit old snapshots
or grading schemes. This package has not been applied to the hosted database.
