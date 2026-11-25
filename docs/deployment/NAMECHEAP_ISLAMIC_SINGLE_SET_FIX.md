# Convert Islamic End-Term assessments 28–32 to one set

Scope confirmed by the school: Islamic Studies P.1–P.5 End-Term uses one set.
Teachers have entered Set One marks in assessments mistakenly configured for two
sets. This command preserves scores and absences, moves the same mark records
to single-set context, increments revisions and returns sheets for review.
Single-set marks count at 100%; the unused stored Set One weight is not applied.

Upload/extract `output/namecheap-islamic-single-set-fix.zip` into the cPanel
application root containing `manage.py`, preserving paths. Activate the existing
application virtual environment and production environment. No migrations,
dependency installation, static collection or restart is needed.

Preview all five in one transaction:

```sh
python manage.py convert_islamic_single_set --assessments 28 29 30 31 32 --actor ws --reason "Islamic End-Term uses one set; preserve entered Set One marks." --settings=config.settings.production
```

The preview rolls back all writes. Check that the displayed assessments and mark
counts match the intended Islamic classes. Conversion rejects non-Islamic,
closed or already-single assessments, any reports, descriptive results, malformed
sets, and any marks or sheets outside Set One (even empty Set Two draft sheets).
If rejected, retain the output for diagnosis; do not delete data to bypass it.
The batch is atomic: failure in any assessment saves no changes in any of them.

After reviewing a successful preview, take the normal database backup and pause
academic editing. Apply the same command with `--apply`:

```sh
python manage.py convert_islamic_single_set --assessments 28 29 30 31 32 --actor ws --reason "Islamic End-Term uses one set; preserve entered Set One marks." --settings=config.settings.production --apply
```

Reload marks pages; close old browser forms first. Verify the existing scores,
finish any missing marks, submit each single-set sheet for review, approve sheets,
close assessments and generate reports normally. No Set Two entry is required.
Approvals are returned for review, with their previous snapshots/status/revisions
stored in admin audit logs. Marks keep IDs, scores, absences, subjects and students.
Unused exam-set rows are retained for audit context; normal single-set workflows
ignore them (a later normal configuration save may remove those unused rows).

This does not change grading schemes, divisions, Main School assessments or the
shared assessment-type default. For future Islamic exams, inspect the one-set
setting before marks entry; a shared two-set type can still default new exams to
two sets. Do not disable a shared type without considering Main School exams.
No hosted changes have been performed by preparing this package.
