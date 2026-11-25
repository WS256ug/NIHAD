# Namecheap nursery report update — 16 November 2026

Package: `artifacts/namecheap-nursery-update-20261116.zip`.

This update targets the Islamic placements baseline with the DOS update installed. It adds Baby/Middle progress levels and learning-area observations. Each assigned teacher enters observations for their learning area and stream. There is no overall class-teacher comment step. Reports go directly to headteacher/DOS review, approval and publication. Roster-import and grade-repair commands are not overwritten.

## 1. Upload and check

Upload the ZIP to `/home/ugatrrvu/private-updates/` and extract into a new empty folder `/home/ugatrrvu/private-updates/nursery-20261116`, outside the website directory. Do not extract directly over the application.

In cPanel Terminal:

```sh
source /home/ugatrrvu/virtualenv/nihad.ugatec.com/3.13/bin/activate
cd /home/ugatrrvu/private-updates/nursery-20261116
python check_nursery_release.py /home/ugatrrvu/nihad.ugatec.com
```

Continue only after `CHECK PASSED`. On failure, retain the output and compare the hosted changes before merging; do not overwrite mismatched files. The check is read-only and accepts the supported baseline or this exact update.

## 2. Back up and apply

Pause staff editing and take a private backup of application files and the production database using the normal cPanel backup process. Keep users out until verification finishes.

From the extracted update folder:

```sh
cp -R apps/. /home/ugatrrvu/nihad.ugatec.com/apps/
cp -R templates/. /home/ugatrrvu/nihad.ugatec.com/templates/
cp -R static/. /home/ugatrrvu/nihad.ugatec.com/static/
cd /home/ugatrrvu/nihad.ugatec.com
python manage.py showmigrations academics --settings=config.settings.production
python manage.py migrate academics --plan --settings=config.settings.production
```

On the supported baseline the plan adds academics migrations 0010 and 0011 (or shows no pending operations if already installed). Stop and investigate unexpected earlier pending migrations.

```sh
python manage.py migrate academics --settings=config.settings.production
python manage.py collectstatic --noinput --settings=config.settings.production
python manage.py check --settings=config.settings.production
```

Use the existing production environment variables. No dependency installation is needed. Restart the Python application in cPanel after successful checks.

## 3. Configure Baby and Middle

Confirm the Nursery section ID and an active School Admin/Super Admin user ID through the administration interface. Substitute the actual numbers for `SECTION_ID` and `ADMIN_USER_ID`:

```sh
python manage.py setup_nursery_progress --section SECTION_ID --actor ADMIN_USER_ID --settings=config.settings.production
```

This idempotent command creates starting progress levels and learning areas, without creating student accounts or enrollments or replacing default section grades. Review subjects and their illustrations; configure Baby/Middle teaching assignments for each learning area, stream and academic period. Existing matched subjects may need illustrations selected manually.

Create the assessment with **Nursery progress report** enabled and a descriptive **Nursery progress levels** scheme. Do not enable Set One/Set Two. Use an assessment type with online-only reporting disabled if PDF/print is needed. See `NURSERY_PROGRESS_REPORTS.md` for full setup.

## 4. Verify before reopening

- Sign in as a Baby/Middle teacher. Open the assessment and assigned learning area/stream; record a progress level and observation for each assessed child. Confirm unrelated assignments are inaccessible.
- Complete sheet review where required, close the assessment and generate reports. They should go straight to headteacher/DOS review with no overall class-teacher comment action.
- Check a draft's screen, print and PDF: learning-area observations, illustrations, school watermark and headteacher comment should appear. Review, approve and publish only when correct.
- Check one existing primary report and confirm DOS navigation still works. Refresh cached browser pages after deployment.

Observation corrections use the existing audited exam/report correction workflow. Do not edit historical published snapshots directly.

## Rollback and status

Before reopening to staff, restore the matching application/database backup together if deployment fails, collect static files and restart the application. Do not restore an old database over subsequent school activity. Do not reverse the nursery migrations after observations have been entered without a reviewed data-preservation plan.

Prepared for manual upload; this session has not changed hosted files or records. Local full-suite validation passed 382 tests; system and migration-drift checks passed.
