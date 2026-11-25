# Development plan

Action links across school, academic, student, account, report and finance pages
use compact Oat outline buttons. Navigation and record-name links stay as links;
table actions wrap to fit narrow screens.

Shared footer stays at the bottom of short pages and follows content on longer
pages without covering forms or tables. It remains hidden in printed reports.

Sidebar refined to 220px wide, with only a centered 80px school logo in the
gold header. The logo link retains an accessible school-name label.

The sidebar logo header uses the logo-inspired golden yellow with dark text
and a circular white logo image above the burgundy navigation.

Visual theme refinement: burgundy sidebar with white text and gold active-link
indicator, white logo panel, warm cream page background, solid primary quick
action and category-colored stat icons/borders (school, academics, finance).

Dashboard refinement: wider content, compact cards grouped into School overview,
Academic tasks and Finance, role-specific quick actions, and an actionable
academic-period setup notice. Repeated Live badges and the duplicate role badge
were removed; figures continue to update on page load.

NIHAD theme: Oat color tokens in static/css/app.css define deep red primary
controls, gold accents, white cards and warm neutral backgrounds. Custom
components share these tokens; success and error states retain semantic colors.

The supplied Nihad school logo is stored locally in static/img/nihad-logo.jpg
and used in the sidebar, sign-in header and browser tab.

All staff roles use Dashboard as their sidebar link and page title. Role-specific
content and the role shown beside the sidebar account name remain unchanged.

Reusable avatars identify the signed-in account and students in lists/profiles.
Student photos use existing authorized image routes; initials are shown when
no photo is available. No external avatar service is used.

Mobile navigation uses an accessible SVG hamburger button with a 44-pixel
touch target, theme colors, visible keyboard focus and wrapping school names.
The sidebar has no close button; tapping outside it or pressing Escape closes it.

Personal account information is accessed by clicking the user's name in the
sidebar footer; the separate My account navigation item has been removed.

Reports and Promotions are nested under the collapsible Academics sidebar menu,
alongside Overview. The menu opens on academic, report and promotion pages;
Promotions remains visible only to roles authorized to manage promotions.

Sidebar organization: Guardians is nested in the collapsible Students menu.
A single Finance link opens the financial overview, which links to fees,
expenses, other income and expense categories. Existing role permissions apply.

Dashboard grid correction: removed Oat's `col-3` span from stat cards because
the dashboard already defines its own four-column grid. Cards now occupy one
track each, with two-column tablet and single-column phone layouts.

Dashboard statistics use responsive Oat UI cards with live values, badges and
detail links. Published report averages include a percentage progress bar;
counts and financial totals do not imply unrecorded targets or monthly trends.

Signed-in navigation now uses the local Oat UI sidebar component, with role-scoped
links, active-page highlighting, POST sign-out, a mobile menu toggle and Escape
to close. Sidebar navigation is excluded from printed reports. The 30 account
and dashboard tests pass after this layout change.

UI correction: the shared request-error banner now stays hidden until an HTMX
failure. An application CSS rule overrides Oat's alert display styling when the
banner has the `hidden` attribute.

Guardian registration refinement: capture an optional National Identification
Number (NIN) when registering a student or adding a guardian contact. Authorized
staff can view and update it on the guardian profile; existing records may remain blank.

Follow the detailed sequence in AGENTS.md section 54. Verify each phase before
starting the next. Always use `.venv` for Python and dependency commands.

| Phase | Scope | Status |
| --- | --- | --- |
| 1 | Project foundation, custom user, settings, base layout | Complete |
| 2 | Accounts, password management, permission helpers, role navigation | Complete |
| 3 | School profile, sections, years, terms, classes and streams | Complete |
| 4 | Students, guardians, enrollment and history | Complete |
| 5 | Teachers, subjects and allocations | Complete |
| 6 | Assessments and marks | Complete |
| 7 | Configurable grading, aggregates and divisions | Complete |
| 8 | Reports, review, publication and PDF/print | Complete |
| 9 | Fees, payments, balances and receipts | Complete |
| 10 | Independent Guardian accounts, family portal and report-access policy | In progress |
| 11 | Expenses and financial summaries | Planned |
| 12 | Promotion and preserved enrollment history | Planned |
| 13 | Role dashboards | Planned |
| 14 | Security review | Planned |
| 15 | Production preparation | Planned |

## Phase 1 deliverables

- Repository and canonical AGENTS.md
- Python virtual environment and pinned dependencies
- Separate base, development (SQLite) and production (PostgreSQL) settings
- Ignored local `.env`, random local secret, and documented `.env.example`
- Custom user model installed in the initial migration
- Six stored role values, password hashing and Django custom-user administration
- Responsive Oat UI base layout and HTMX sign-in with ordinary form fallback
- Protected workspace and CSRF-protected POST logout
- Static/media configuration and local vendor assets with licenses
- Authentication and configuration tests

## Phase 1 verification

- 21 automated tests pass on SQLite.
- Django system check, migration drift check and dependency check pass.
- Production deployment checks and manifest static collection pass with temporary
  configuration values, without connecting to a PostgreSQL database.
- Local server responds to the sign-in page and all frontend assets.
- Live HTTP checks pass for HTMX and ordinary sign-in, the protected workspace,
  admin pages and POST sign-out. The temporary verification account was removed.
- No connected browser was available; visual desktop/mobile verification remains
  outstanding. A live PostgreSQL integration check remains part of deployment work.

## Phase 2 deliverables and verification

- Six protected role workspaces, login redirects and role-specific navigation.
- Shared role checks, route decorators and scoped account querysets.
- Account list, search, role filter, pagination, creation and editing.
- Confirmed activation/deactivation, with no account deletion in the portal.
- School Admins manage ordinary Headteacher, Teacher, Bursar and Guardian accounts.
- Super Admins additionally provision School Admins; privileged accounts and
  Django permission editing are restricted to Super Admins in Django admin.
- Profile display, password change and email-token password recovery.
- Password reset tokens expire after one hour and cannot be reused.
- Database constraint and form validation keep Super Admin role, superuser and
  staff flags consistent.
- Account mutations create Django admin audit entries inside the same transaction.
- Development reset mail stays in the server console; production SMTP is configurable.
- All 48 tests pass, including the cross-role access matrix, forged privileges,
  scoped targets, CSRF, password validation, token expiry and session invalidation.
- Django system, migration drift and dependency checks pass.
- Migration 0002 is applied to local SQLite. Production deployment checks and
  static collection pass with temporary configuration values.
- Live HTTP checks pass for all six roles, account creation/editing/status changes,
  password changes, password reset and rejected token reuse. Temporary test
  accounts were removed, and the development server serves the updated routes.
- Browser visual checks and live PostgreSQL/SMTP integration remain outstanding.

## Phase 3 deliverables and verification

- School profile with contact details, currency, ranking preference and the future
  guardian report-access policy; the configured school name appears in the portal.
- Configurable sections, academic years, terms, classes and optional streams.
- Searchable, paginated lists and creation/editing/status confirmation forms.
- School Admin and Super Admin access checks on every configuration route.
- One current year and optional term, saved together on the single school profile.
- HTMX term choices restricted to the selected active academic year.
- Valid date ranges, non-overlapping periods, scoped unique names and date-based term ordering.
- Parent relationships cannot be reassigned after creation. Referenced parents
  use protected foreign keys; configuration is deactivated instead of deleted.
- Active children and current periods prevent invalid parent deactivation.
- Transactional writes, audit fields and Django admin log entries; Django admin
  displays configuration read-only so edits use the validated portal.
- Both school migrations are applied to local SQLite.
- All 79 tests pass across Phases 1â€“3; system, migration and dependency checks pass.
- Live HTTP checks passed against an isolated SQLite database for first-time setup,
  record creation, current-period changes, date protection, activation, HTMX
  search and role restrictions. No sample school data was added to development.
- Production configuration and static collection checks pass. Browser visual
  checks and live PostgreSQL/SMTP integration remain outstanding.

## Phase 4 deliverables and verification

- Student registration, permanent sequential IDs, profiles, admission numbers,
  status changes and protected photos. Pillow validates and re-encodes uploads.
- Guardian account/profile registration and reuse of existing Guardian accounts.
- Multiple student/guardian links, relationship and emergency-contact details,
  one active primary guardian per student, and confirmed link deactivation.
- Enrollment by academic year, section, class and optional stream; historical
  entries, one current enrollment per student/year, and explicit closure.
- Enrollment context is immutable. Closed records cannot be reopened or changed.
  Dates must fit the year, follow admission and not overlap within the same year.
- Search, history-aware section/year/class/stream filters, pagination and HTMX
  stream choices with ordinary form fallback.
- School Admin/Super Admin management and Headteacher read-only student access.
  Teacher, Bursar and Guardian student access awaits the corresponding scoped modules.
- Transactions, audit entries, protected relationships and read-only Django admin.
  School date/status changes cannot invalidate enrollment history.
- The student migration is applied to development SQLite. All 123 tests pass;
  system, migration-drift and dependency checks pass.
- Production deployment checks and manifest static collection pass with temporary
  configuration values, without connecting to a live PostgreSQL database.
- Live HTTP checks passed against an isolated database for sign-in, registration,
  guardian linking, enrollment, overlap rejection, preserved history, HTMX and
  role restrictions. Verification data was cleared from that isolated database.
- No browser was connected; visual desktop/mobile checks remain pending. Live
  PostgreSQL concurrency and SMTP checks remain part of deployment verification.

## Term ordering refinement

- Removed the Sequence form field, database column and sequence constraints.
- Terms are ordered by start date within each academic year, including current-period choices.
- Names, dates, active status and current-period relationships are retained.
- Migration `schools.0003_terms_order_by_start_date` is applied to development SQLite.
- Creation, date editing, list order and HTMX term choices are covered by the test suite.

## Next phase

Phase 5 adds teacher profiles/accounts, configurable subjects, teaching assignments,
class-teacher assignments and assignment validation. Test authorization against
the student's enrollment context before granting teachers access to student records.

## Approved scope revision and remaining work

The user requested completion of all remaining phases. Guardian contacts are
captured during student registration; guardians no longer have separate accounts.
The student portal uses the permanent student registration number and a password.
Existing guardian contact data is migrated before old logins are retired. Portal
passwords are issued/reset by administrators and must be changed on first use.

Work proceeds through teacher/subject assignments, assessments and marks, grading,
report review/publication/PDF, fee charges/payments/receipts, portal fee/report
access, expenses, promotion, dashboards, security and production preparation.
Each milestone is verified before proceeding; deployment credentials and external
infrastructure are not assumed to exist.

## Phases 5â€“6 verification

Teacher profiles, subjects, teaching and class-teacher assignments are implemented.
Teachers see assigned students and enrollment history. Assessment types, class/stream
assessments, open/close controls, and audited marks entry enforce assignment scope,
score limits and revision checks. All 151 tests passed after Phase 6; migrations are
applied to development SQLite.

## Latest role clarification

The user subsequently specified individual accounts for Super Admin, School Admin,
Headteacher, Teacher, Bursar/Finance and Guardian. This supersedes the earlier
removal of independent Guardian logins. Guardian contacts remain part of student
registration, with account provisioning/linking from the guardian profile. Existing
student-number portal access remains separately supported.

## Phases 7â€“9 verification

Configurable numeric/descriptive grading, grade boundaries, required/best-N/all
aggregates, divisions and optional tied ranking are implemented. Used grading is
protected. Reports support immutable snapshots, class-teacher comments, headteacher
review, approval, publication and versioned correction. HTML/print and PDF access
share server checks; a rendered sample PDF was visually verified. All 168 tests
passed after Phase 8. Phase 9 adds fee templates, immutable student charges, Decimal
payments, idempotent submission, receipts, statements, outstanding balances and
explicit payment/charge reversals; its ten targeted tests pass.

## Student religion field

- Replaced student address with optional free-text religion (up to 100 characters)
  in registration, editing and profiles; guardian addresses remain unchanged.
- Migration students.0005 removes student address and adds religion; applied locally.
- All 214 tests pass; Django system and migration-drift checks pass.
- Next milestone: continue the remaining planned application phases.

## Student gender and address label refinement

- Student gender now requires Male or Female, enforced by forms and a database
  constraint, without an automatic default. Existing local records already comply.
- Guardian contact forms label the address field simply Address.
- Migration students.0006 applied; all 214 tests, system checks and migration-drift
  checks pass. Next milestone: continue the remaining planned application phases.

## Action link styling

- Applied Oat button, outline and small classes to action links across the workspace,
  including account creation, editing, marks, fees, reports and account recovery.
- Added the required button class: role="button" alone does not activate Oat styling.
- All 214 tests and Django system checks pass; template audit confirms consistent
  classes on button links. Next milestone: desktop/mobile visual verification.

## Visible checkbox controls

- Shared form checkboxes use explicit 20px controls beside clickable labels, with
  keyboard focus outlines on the checkbox. No surrounding border or highlight.
- Excluded checkboxes/radios from text-input styling that hid checked backgrounds
  and collapsed checkbox widths. This includes the emergency-contact control.
- All 214 tests and Django system checks pass. Next milestone: browser visual QA.

## Back navigation styling

- Standardized 22 back links with a shared decorative arrow, quiet text styling,
  44px minimum click target, hover feedback and visible keyboard focus.
- Refined after screenshot feedback: removed the box, softened the text color,
  added heading spacing and removed the repeated School setup eyebrow on lists.
- Kept native link semantics and explicit destinations; back links are hidden
  when printing and long labels wrap on narrow screens.
- All 214 tests, Django system checks and migration-drift checks pass.
- Next milestone: desktop/mobile browser visual QA.

## School setup form dialogs

- Added native Oat-styled dialogs with HTMX loading and saving for section,
  academic year, term, class and stream create/edit actions.
- Reused Django forms, authorization, CSRF checks and transactional services.
  Validation preserves input; saving refreshes the current filtered/paginated list.
- Added loading/error feedback, duplicate-submit prevention, focus management,
  unsaved-change confirmation and mobile-sized scrollable dialogs. Full-page
  form links remain available as a fallback.
- All 218 tests pass, including four new dialog tests; system checks,
  migration-drift checks and JavaScript syntax checks pass.
- Next milestone: desktop/mobile interactive browser QA. No browser connection
  was available during implementation.

## Direct school setup popup follow-up

- Create/edit links now declare their HTMX dialog target directly. The request
  handler opens the dialog immediately while the form loads, without navigating.
- Versioned the application script URL to refresh previously cached handlers.
- Added coverage for the Create academic year link and a JavaScript regression
  test for popup opening, repeated requests and preserving entered form data.
- All 219 Django tests and the JavaScript regression test pass; system,
  migration-drift and JavaScript syntax checks pass.
- Next milestone: browser click-through verification; no browser is connected.

## Dialog error visibility fix

- Extended the existing Oat alert visibility override to dialog error messages:
  hidden alerts stay hidden until a request fails. Versioned the stylesheet URL
  so refreshing the page loads the correction.
- All 219 Django tests, the JavaScript regression test and system checks pass.
- Next milestone: browser visual verification of dialog loading and error states.

## Remaining workspace forms in dialogs

- Extended the shared dialog to account management/password changes, school
  profile/current period/status, student registration/editing, guardian access
  and links, enrollment, academic configuration, marks, report actions, fee
  structures/charges/payments/reversals, expenses and promotions.
- Shared template context and success responses reuse existing forms, service
  transactions and permissions. Multipart requests preserve photo upload support.
  Confirmations retain record names; form errors stay inside the dialog.
- Saving refreshes the workspace with its existing query filters and provides a
  saved-result link. Promotion creation and decisions continue inside the dialog.
  Dashboard form shortcuts use the same behavior; direct URLs remain available.
- Long forms and decision tables get wider responsive dialogs; closing protects
  unsaved input and loading/error feedback is shared across forms.
- All 228 Django tests and four JavaScript tests pass. System, migration-drift
  and JavaScript syntax checks pass.
- Next milestone: interactive desktop/mobile browser verification, unavailable
  in this session because no browser is connected.


## Simplified section grades

- Removed scheme management from the workspace and scheme selection from
  assessments. Grades and divisions now use section selectors. Legacy scheme
  list/form links redirect to Grades.
- Added automatic internal versions and readiness checking. Transactions preserve
  historical grades, division rules and existing aggregation policies.
- Assessments can be created with incomplete grading; ready grades are selected
  automatically for unconfigured assessments. Reports still require ready grades.
- Removed the section status messages and explanatory paragraph per screenshot.
- Verification: all 237 Django tests and four JavaScript tests pass, along with
  system and migration-drift checks. No database migration required.
  Next milestone: browser verification of simplified
  grade entry and assessment creation.


## Whole-class marks workflow

- Completed editable subject/stream sheets, partial saves, complete submission,
  reviewer approval/return, explicit absence, saved grades and progress counts.
- Added keyboard navigation, unsaved-change protection, duplicate-submit guard,
  roster/revision checks, atomic saves, and audit records.
- New assessments require approved current sheets before closing/report creation.
  Historical assessments and report snapshots remain compatible; report
  correction returns sheets for editing and renewed approval.
- Added reviewer dashboard tasks, Marks entry navigation, read-only submission
  administration, and reviewed sheets in the demo seed workflow.
- Applied academics.0004 locally. All 254 Django tests and seven JavaScript
  interaction tests pass, along with system and migration-drift checks.
- Next milestone: desktop/mobile browser verification of marks entry and review;
  no browser is connected in this session.

## Marks subject selection follow-up

- Confirmed the current assessment has only an eligible English assignment.
- Marks sheets now explain missing subject assignments and link administrators to teaching assignments; teacher permissions remain enforced.
- Explicit sheet selection takes precedence over legacy subject URL filters.
- Verification: all 18 marks-sheet tests and Django system checks pass.
- Next milestone: configure the remaining subject assignments and verify the workflow in a browser.

## Simplified close-marks confirmation

- Removed the checkbox from closing marks; the confirmation names the assessment and explains that all subjects will be locked.
- Replaced Save changes with Close marks entry. The marks-page action appears only when every eligible subject sheet is approved and current.
- Direct close requests also check sheet readiness; cancellation and dialog responses are preserved.
- Targeted marks-sheet tests (19) and Django system checks pass. Next milestone: browser verification of the confirmation.
- Final verification: all 256 Django tests pass; system, migration-drift and diff checks pass.

## Assessment action placement

- Moved the marks link from the record name to Actions beside Edit. Open assessments offer Enter marks to admins/teachers; other states and reviewers show View marks.
- Teachers and headteachers retain the Actions column without gaining editing controls.
- Verification: 10 assessment tests and Django system checks pass. Next milestone: visual browser verification.

## Whole-number grade ranges

- Validation and calculation now share effective boundaries for consecutive integer bands, preserving shared-boundary grading and rejecting real gaps/overlaps.
- Report generation refreshes readiness for previously rejected, unused integer-band configurations with an audit entry. Existing report snapshots are preserved.
- Updated field help and checked the saved Primary ranges at decimal boundaries. Next milestone: retry report generation in the workspace.
- Verification: all 257 Django tests pass; system and migration-drift checks pass. No schema migration required.

## Clear stale sign-in feedback

- Request errors can be dismissed and clear when sign-in fields are edited or another request starts. Removed the unsupported connection diagnosis from the banner.
- Refreshed static asset versions so browsers fetch the update. Django checks and seven JavaScript tests pass.
- Next milestone: browser verification of sign-in feedback.

## Guardian contacts without separate accounts

- Kept contact details and student links; guardian profiles now direct staff to student portal access.
- Disabled guardian sign-in, existing guardian sessions, provisioning endpoints/services and role selection by default. Historical users and links are retained; opt-in legacy behavior remains tested.
- Demo seeding follows the contact-only default. Updated current requirements in AGENTS.md and product/schema/user documentation.
- Verification: all 259 Django tests pass, with system and migration-drift checks clean. No data deletion or schema migration required.
- Next milestone: browser verification of registration, contact editing and student portal sign-in.

## Report number display

- HTML, print and PDF reports remove trailing decimal zeros from scores, totals, averages and maximum scores, without rounding or changing stored snapshots.
- Verified 80.00 to 80, 80.50 to 80.5, fractional precision, zero and absent values. All nine report tests and Django checks pass.
- Next milestone: visual report verification in the browser.

## Sign-in school logo

- Replaced the welcome panel's promotional text and school illustration with the existing school logo, centered and scaled responsively.
- Updated static asset versions. Django system checks pass. Next milestone: visual browser verification of desktop/mobile sign-in.

## Transparent school logo

- Added a transparent PNG of the school logo and updated sign-in, header/sidebar and favicon references.
- Verified an RGBA alpha channel with transparent pixels; Django system checks pass. Original JPEG retained.
- Next milestone: visual browser verification against the sign-in background.

## Consistent login pages

- Staff and student login now share the transparent school-logo panel and responsive two-column layout.
- Login views suppress desktop and mobile navigation; the normal workspace layout is unchanged.
- Preserved student registration-number fields, validation, HTMX form targets and staff/student switching links.
- Verified both login responses render the shared layout without navigation; Django checks pass. Next milestone: desktop/mobile browser review.

## Superuser configuration administration

- Removed Administration navigation and dashboard shortcut from the user workspace. Django admin remains available directly at /admin/.
- Enabled audited superuser create/update operations for school structure, subjects, assessment types and guardian contact details. Model validation still runs.
- Delete is limited to unused configuration; school deletion and records with dependencies are blocked. Workflow/financial/history models remain read-only. Guardian account links cannot be edited here.
- Added tests for real admin create/update/delete, audit ownership and protected permissions. Next milestone: browser verification of admin forms.


## Full superuser CRUD administration

- Enabled active superusers to create, view, update and delete all registered domain records at `/admin/`, including financial and historical records, as requested. Bulk deletion uses Django's confirmation and audit logging.
- Superuser admin corrections may change previously immutable fields; ordinary workspace services retain their existing history and financial restrictions. Field validation, database constraints, protected relationships and the single-school rule still apply.
- Admin student creation allocates unique registration numbers transactionally; assignment sections and new expense/income metadata are populated automatically. Guardian account provisioning stays disabled and student photos remain managed through the student workspace.
- Verification: all 263 Django tests pass, including actual financial CRUD, student number allocation and superuser/non-superuser permissions. Django system and migration-drift checks pass.
- Next milestone: browser verification of the expanded admin forms and correction workflows.


## Optional marks review, generated references and forward promotions

- Marks review is off by default and disabled for existing assessments by migration 0005. Administrators can enable Require marks review when editing an assessment. Saving marks no longer enables review automatically; disabled review hides submission/review actions and rejects forged review requests. Completed sheets can close and generate reports without approval while review is off.
- Payment recording generates sequential PAY-year-number references transactionally alongside receipts. References are no longer entered on the payment form; repeated requests return the same payment/reference.
- Promotion destination choices include only later active academic years and higher configured classes. Section order followed by class order defines progression, with form/model/service enforcement. Repetition continues in the source class in a later year. Dependent choices refresh inside both full-page and dialog forms.
- Configured the existing local PRIMARY ONE and PRIMARY TWO class orders as 1 and 2; both were previously 0.
- Numeric inputs, financial displays and report/receipt output trim unnecessary decimal zeros without changing stored Decimal values or removing fractional precision.
- Applied the review-default migration locally. Browser verification could not run because no browser is connected; automated tests cover form refresh responses and preserved dialog submission attributes.
- Next milestone: browser verification of promotion dropdown changes and the optional review checkbox when a browser is connected.
- Final verification: all 270 Django tests pass; system checks, migration-drift check and diff check pass.


## Student religion choices

- Religion now uses an optional dropdown with Moslem, Christian and Other in registration, editing and Django admin. Django model/form validation rejects values outside these choices.
- Applied migration 0007 locally: normalized Islam/Muslim/Moslem to Moslem, Christian/Christianity to Christian, other nonblank values to Other, and preserved blanks.
- Verified registration/edit/profile coverage and choice validation; system and migration-drift checks pass.
- Next milestone: continue student profile refinements as requested.
- Final verification: all 271 Django tests pass.


## Guardian-only contact details

- Removed Student.contact_phone from the model, registration/edit forms and student profile. Guardian phone/email fields and linked guardian contact displays remain available.
- Applied migration 0008 locally to remove the student contact column. Updated registration coverage to verify that guardian phone remains and student contact phone is absent.
- System and migration-drift checks pass. Next milestone: continue student registration refinements as requested.
- Final verification: all 271 Django tests pass; diff check is clean.


## NBS registration numbers for new students

- New registrations through the student workspace and Django admin now use NBS-0001 format with a minimum of four digits; numbers naturally expand after 9999.
- Kept the existing transactional counter, existing student numbers, portal usernames and historical records unchanged. No schema or data migration is needed.
- Updated registration and admin tests to verify the NBS format and continued numbering alongside legacy STD records.
- Next milestone: continue registration refinements as requested.
- Verification: all 271 Django tests pass; system, migration-drift and diff checks pass.


## Promotion decision terminology and probation

- The promotion decision dropdown now offers Promoted, Promoted On Probation and Try Again.
- Both promotion outcomes advance to a higher class in a later academic year. Try Again repeats the source class/stream in that later year.
- Probation is stored as a distinct promotion decision and included in the historical snapshot; student and completed source enrollment status remain Promoted. Legacy transfer, withdrawal and graduation decisions remain readable and preserved.
- Updated draft preview and batch instructions. Applied promotions migration 0002 locally; system and migration-drift checks pass.
- Next milestone: continue promotion workflow refinements as requested.
- Final verification: all 273 Django tests pass, including probation advancement and exact dropdown choices; diff check passes.


## End-Term Set One and Set Two

- Added ExamSet under Assessment, with separate marks and review submissions per set. Legacy single-assessment marks remain unchanged and retain their uniqueness constraints.
- Assessment types can default to two numeric exam sets. The migration enables the existing End OF Term type and eligible empty assessments; existing populated/closed assessments and report snapshots remain unchanged. Descriptive nursery assessments remain single assessments.
- Assessment configuration defaults to 50% per set. Set One's weight is configurable; Set Two receives the remainder. Weights and mode cannot change after marks, submissions or reports exist.
- Teachers select a set on the existing marks sheet. Authorization, revisions, roster signatures, review locks and correction workflows remain enforced per set. Both sets must be complete before closing/generating an End-Term report.
- Reports combine only the two sets belonging to that assessment using Decimal arithmetic, then calculate grades, aggregate, division and optional ranking. Mid-Term never enters the End-Term calculation. Absence in either set produces an absent final subject result and suppresses incomplete overall results/ranking.
- HTML, print and PDF reports show both sets, their weights and the final subject mark. Snapshots retain the set scores and weights for historical revisions. Teacher dashboard pending marks count both sets.
- Applied academics migration 0006 locally and verified End OF Term defaults to two sets while Mid-Term and Arabic Mid-Term remain single assessments.
- Verification: all 281 Django tests pass, including separate entry/review, weighted totals, exclusion of Mid-Term, absence, missing sets, forged set selection and correction snapshots. System, migration-drift and diff checks pass.
- Next milestone: browser review of set selection and report layout; create the next End OF Term assessment through the existing assessment form.


## Mid-Term online report layout

- Added a compact responsive online report showing student registration/class details, applicable result summaries, subject marks/grades/points and class-teacher/headteacher comments. No signature, stamp or promotion section is shown.
- Added assessment-type screen-only report configuration. Migration 0007 enables it for existing Mid-Term and Arabic Mid-Term types; End-Term export remains enabled. Existing snapshots are unchanged.
- Screen-only reports omit print/download controls and reject direct print/PDF endpoint requests after existing authorization and fee-access checks. The PDF generator also enforces the policy.
- Approval, publication, historical versions, ranking configuration and student isolation continue through the shared report workflow.
- Applied the migration locally. Targeted staff/portal/export/fee-policy tests and system/migration-drift checks pass.
- Next milestone: visual browser review of the Mid-Term layout, followed by the End-Term report design when requested.
- Final verification: all 286 Django tests pass; system, migration-drift and diff checks pass.

## Mid-Term separator encoding fix

- Replaced question marks introduced during template writing with HTML entities for middle-dot separators and missing-value dashes.
- All five Mid-Term report tests and Django checks pass. Next milestone: continue report visual review.

## End-Term report layout

- Completed the branded End-Term screen, browser-print and A4 PDF layouts with the school logo, student information/photo, exam-set weights, final marks, applicable summaries, comments, signature spaces and a stamp area.
- End-Term uses only its recorded Set One/Set Two results. Mid-Term stays screen-only. Legacy and descriptive reports remain supported, and absence/ranking rules and authorization/fee checks remain enforced.
- New snapshots capture student demographics, school contact details and the next configured term date. Comment author names/dates are recorded before approval. Confirmed promotion decisions are captured only when generating the final configured term's report; subsequent decisions do not rewrite historical snapshots.
- Visually checked a one-page eight-subject PDF and a multi-page stress report with repeated table headers and lengthy comments. Sample-only previews are in output/pdf; no student data was used. Browser visual review remains a next milestone.
- Next milestone: review the End-Term layout with school staff using an actual draft report and confirm school contact details and term dates.
- Final verification: all 289 Django tests pass; Django system, migration-drift and diff checks pass.

## End-Term burgundy school palette

- Applied burgundy and white with charcoal text, soft blush surfaces and restrained gold accents to End-Term HTML, browser print and PDF output.
- Refreshed the sample PDF and image; visually verified the one-page layout. Added a PDF binary Git attribute to prevent line-ending conversion of report artifacts.
- Next milestone: school review of the updated palette in the browser and a printed draft.
- Verification: all 289 Django tests pass; system and migration checks pass; refreshed PDF visually checked.

## Installable PWA with online school operations

- Added the public web app manifest, school-logo icons, standalone launch, shared template integration and root-scoped service worker.
- The offline fallback is embedded in the worker; no school records or responses are stored in Cache Storage and no submissions are queued or replayed. Existing authentication and role/fee checks remain in place.
- Public PWA endpoints remain accessible during mandatory password changes without exempting other workspace routes.
- Verification: all 292 Django tests and three service-worker behavior tests pass; system, migration-drift and diff checks pass. Browser installation verification remains pending because no connected browser is available in this session.
- Next milestone: deploy with HTTPS and collected static assets, then verify Chrome installation, standalone launch, offline fallback and reconnection on the target devices.

## Automatic headteacher comments

- Added the three phrase groups supplied in the headteacher's reference image, with minor punctuation/grammar cleanup. Report generation chooses one stable comment using the saved overall percentage average, including combined End-Term results.
- Default cutoffs are outstanding >=80%, moderate >=50% and <80%, and low <50%. Both cutoffs are editable in the school profile, validated in forms/models and constrained in the database.
- Stored the generated suggestion and cutoff values in each report snapshot. Headteachers can edit the prefilled text before approval; approval and correction permissions remain enforced. Existing uncommented reports awaiting review receive a suggestion in the review form without GET requests changing records.
- Descriptive, missing-average and absent results require manual comments. Existing approved/published reports are preserved.
- Verification: all 300 Django tests pass, including cutoff boundaries, deterministic selection, manual fallbacks, configurable thresholds, review overrides and historical preservation. System, migration-drift and diff checks pass. Applied schools migration 0004 locally.
- Next milestone: confirm the 80%/50% defaults with the school and review generated comments on a draft report.

## Automatic class-teacher comments

- Class teachers now use the same automatic phrases and configurable performance cutoffs as headteachers. New reports store both suggestions; existing uncommented drafts receive a prefilled suggestion in the class-teacher form.
- Teachers can edit the comment before submission. Blank submission retains the saved text or generates a suggestion; incomplete/descriptive results still require manual text. Assignment checks, explicit submission, approval and published-history protections remain enforced.
- Shared school-profile fields are labelled Report comments. No additional migration is required.
- Verification: the full 305-test run passed 304 tests and exposed a setup error in one new test; after correcting that fixture, all five class-teacher tests pass. System, migration-drift and diff checks pass.
- Next milestone: school review of both automatic comments on a draft report.

## MySQL production connection preparation

- Added DJANGO_DATABASE_BACKEND=mysql with MYSQL_DATABASE, MYSQL_USER, MYSQL_PASSWORD, MYSQL_HOST and MYSQL_PORT, strict SQL mode, utf8mb4, InnoDB and read-committed isolation. PostgreSQL remains the default; development stays on SQLite.
- Added optional requirements-mysql.txt and documented cPanel environment configuration. No credentials or existing database data were changed.
- Verification: all 308 tests pass on local SQLite, including MySQL settings selection and missing-credential checks; system, migration-drift and diff checks pass. No live MySQL server was available for verification.
- Not yet a completed MySQL deployment: conditional uniqueness needs compatible database enforcement; MariaDB expression-index differences and backup/restore also need validation.
- Next milestone: obtain the Namecheap database server version, implement compatible uniqueness constraints, and run migration/workflow tests against an isolated matching database before live deployment.

## Namecheap trial driver without compiler access

- Added an explicit MYSQL_DRIVER=pymysql option for MySQL mode only and pinned PyMySQL 1.2.3 in requirements-namecheap.txt. Uses the driver's provided MySQLdb compatibility API without overriding driver version numbers.
- Installed the pure-Python wheel in the local virtual environment and verified Django backend loading/connection parameter construction without a live database. PostgreSQL and SQLite never activate the trial driver.
- Verification: all 311 tests pass on local SQLite, including subprocess checks for optional-driver activation and backend isolation. System, migration-drift and diff checks pass.
- Next milestone: upload the settings/requirements to Namecheap, install the driver, set MYSQL_DRIVER=pymysql and run the live database check. MariaDB schema constraint and backup compatibility remain outstanding; this change resolves only the compiler-dependent driver installation.

## Passenger static asset serving

- Added pinned WhiteNoise 6.12.0 to shared requirements and enabled its middleware in production after SecurityMiddleware. Compressed manifest storage serves collected hashed assets through WSGI/Passenger with correct content types.
- The fix addresses CSS, JavaScript, logo and PWA icon 404s when no public static alias is configured. No media directories or secrets are exposed; development serving and database selection remain unchanged.
- Verification: all 312 tests pass, including actual collectstatic and requests for hashed CSS/JS/PNG assets plus negative checks for private paths. System, migration-drift and diff checks pass.
- Next milestone: upload production.py and requirements.txt to Namecheap, install dependencies, collect static files, restart Passenger and confirm the styled login page. Cloudflare-injected script CSP warnings are separate from static asset delivery.

## Mobile student table readability

- Set minimum widths for the student table and identity column, keeping names readable and registration numbers on one line with horizontal scrolling.
- Verification: Django check and all 44 student tests pass. Mobile browser appearance still needs visual verification.
- Next milestone: upload static/css/app.css, collect production static files, restart the hosted app and verify the student list on a phone.

## Separate Islamic Studies reports (2026-10-01)

- Added Main School/Islamic Studies groups to subjects and assessments, separate assessment uniqueness, and religion-based marks/report eligibility. Registration displays Islam while preserving the existing Moslem stored value.
- Islamic Mid-Term/End-Term report snapshots identify the group and calculate results/ranking from only that assessment's subjects and eligible students. Existing publication, portal access, fee policy and two-set workflows remain in use.
- Historical participation remains available for corrections after religion edits; used subjects and assessment groups cannot be reassigned. Existing records migrate to Main School without rewriting report snapshots.
- Verification: all 326 tests pass on SQLite, including 14 Islamic report tests; Django check and migration-drift checks pass. Local migrations applied. Hosted MySQL deployment and visual review have not been performed.
- Next milestone: upload the updated code and two migrations to Namecheap, run migrate/check, restart the app, and configure Islamic subjects and assessments using ISLAMIC_STUDIES.md.

## Report grading key (2026-10-01)

- Added a compact Grade / Range (%) key beside the school stamp in End-Term HTML, print and PDF output. Mobile layouts place the key above the stamp.
- New report snapshots preserve the assessment's effective percentage intervals, including exclusive upper boundaries and consecutive integer bands. Descriptive reports omit the numeric key; existing snapshots without saved ranges remain unchanged. Generate drafts again or use the existing correction workflow for published reports to obtain the key.
- Verification: all 328 Django tests pass; system, migration-drift and diff checks pass. Visually verified the one-page PDF preview using local report data without saving changes to the database. Browser/mobile visual verification remains pending.
- Next milestone: school review of the grading-key preview, then deploy the code, collect static files and generate new reports.

## School logo report watermark (2026-10-02)

- Added the existing school logo as a centered 110 mm watermark at 5% opacity in End-Term HTML, browser print and every PDF page. The decorative HTML image is hidden from assistive technology and does not intercept clicks. Marks retain translucent alternating row shading so the watermark remains visible behind readable text.
- This is a presentation change; existing reports receive the watermark when viewed/downloaded without changing saved results or requiring migrations.
- Verification: all 328 tests passed; all five End-Term layout tests passed again after the final PDF shading adjustment. Django system and migration-drift checks pass. Visually verified the one-page PDF preview. Browser and physical print appearance remain to be checked.
- Next milestone: upload artifacts/namecheap-report-update.zip, collect static files, restart the hosted Python app and review HTML/print and PDF output on Namecheap.

- Watermark visibility adjustment: increased HTML/print and PDF opacity to 10% following school feedback.

## Individual fee agreements (2026-10-04)

- Added audited fee concessions and separate reversal records against each student's assigned term charge. Standard fee structures, original charges and receipts remain intact.
- School administrators and bursars can open Fees > student statement > Set agreed fee, enter the total agreed fee for that charge and record the approval reason. Statements show original/agreed fees and concession history; PDF statements include concession records. If a term has several charges, agreements apply individually to the selected charge.
- Net charges now subtract active concessions consistently in payment limits, new receipt balances, statements, finance summaries, outstanding lists and all existing report-access checks. Reversals restore the amount owed. Report clearance retains the existing overall-balance policy, including other terms; this does not introduce term-specific clearance.
- Duplicate agreements, cancelled charges, invalid amounts and agreements below payments already received are rejected. Reverse the prior concession before recording a replacement. No credit/refund workflow is introduced.
- Migration 0003 applied to local development SQLite. All 334 tests pass; the 16 finance/agreement tests passed again after the final statement display change. Django system, migration-drift and diff checks pass. Tests cover negotiated clearance on HTML/print/PDF, report lists and student portal, reversal, payment limits, invalid agreements, staff authorization, CSRF and audit rollback.
- Next milestone: deploy the finance code and migration, run migrate, and review the agreement dialog and statements in the hosted school workflow. Browser/mobile visual verification remains pending.

## Simplified student fee display (2026-10-04)

- Student fee statements now use Charged, Paid and Balance. Each charge shows the student's applicable amount, including any approved agreement, without exposing the original fee or concession history. Payments and receipts remain available.
- Staff statements retain original/agreed fees, approval details and reversal controls. Internal charge-cancellation reasons are also hidden from portal users. Balance calculations and report clearance are unchanged.
- Added a portal/staff visibility regression test covering standard fees, negotiated fees, payment totals and hidden internal details.
- Verification: all 335 tests pass; Django system, migration-drift and diff checks pass. Browser visual review remains pending.
- Next milestone: deploy the template change with the fee-agreement implementation and visually review the student fee page on desktop/mobile.

## Student portal fees navigation (2026-10-04)

- Added Fees and payments to the student sidebar, linking to the signed-in student's existing protected fee statement. The link is highlighted on the fee page and appears only for a linked student account.
- Verification: all 43 portal, accounts and fee-agreement tests pass; Django system and diff checks pass.
- Next milestone: deploy the navigation update and review the student sidebar on desktop/mobile.

## Portal fees summary card (2026-10-04)

- Removed the View fees, payments and receipts button from the portal home card; Charged, Paid and Balance remain, with detailed fees available from the student sidebar.
- Verification: all 17 portal/family tests and Django system check pass; diff check passes.
- Next milestone: deploy the updated portal template and review the summary card in the browser.

## Student reports navigation and summary (2026-10-04)

- Added Reports to the student sidebar, with an active state for report pages. Portal home now shows an available-report count, no-published-reports message or fee-clearance message instead of report versions and individual links.
- Added a dedicated parent report list showing year, term, assessment and supported View/Print/PDF actions, newest academic periods first. Islamic Studies reports remain identifiable. Blocked students see their balance and a Fees and payments link.
- Published-report scope, latest published revisions, student isolation and server-side fee checks remain enforced. Staff retain workflow filters and revision details; portal HTML/print hides internal revisions and correction reasons.
- Next milestone: deploy the updated portal views/templates and visually review desktop/mobile report navigation. Browser review remains pending.
- Verification: all 336 tests pass, including report actions, negotiated-fee restrictions, portal summaries and hidden revisions; Django system, migration-drift and diff checks pass.

## Class fee assignment (2026-10-12)

- Added Fees > Assign class fees. Select a fee structure identifying the class, term, category and optional stream, then confirm assignment to matching current enrollments. Individual assignment remains available for student-specific categories and exceptions.
- Class assignment uses the fee structure's academic year and stream and excludes enrollments starting after the term. Existing assignments (including cancelled charges and negotiated agreements) are skipped, so repeat submissions can add newly enrolled students without duplicate charges.
- The batch uses the existing audited charge service inside one transaction and retains school-admin/bursar permissions. Failures roll back the entire batch. No database migration is required.
- Verification: all 341 tests pass, including five new class-assignment tests for filtering, duplicate prevention, cancellation preservation, rollback, permissions, confirmation and form submission. Django system, migration-drift and diff checks pass. Browser visual review remains pending.
- Next milestone: deploy the updated finance code and review class fee assignment in the hosted school workflow.

### Namecheap class fee update package

- Prepared `artifacts/namecheap-class-fees-update-20261012.zip` with the five changed runtime files, regression tests, this plan, installation guide and SHA-256 manifest. Requires the October 4 fees/portal baseline; no additional migrations, dependencies or static assets.
- Next milestone: upload and extract in the hosted application root, run the guide's checks, restart the cPanel Python application and verify class assignment. Hosted deployment remains pending.

## Namecheap portal update package (2026-10-04)

- Prepared artifacts/namecheap-portal-fees-update-20261004.zip with the finance agreement migration, portal/sidebar/report changes, regression tests and NAMECHEAP_PORTAL_UPDATE.md. Archive uses application-root paths and includes a SHA-256 manifest; private/local files are excluded.
- Validation: existing 336-test suite passed; packaging-time system and migration-drift checks passed. Hosted database migration and browser verification remain pending.
- Next milestone: back up the hosted application/database, upload and extract the archive, run the documented production migration/check commands, restart the existing cPanel Python application and verify student/staff workflows.

## Position based on total score (2026-10-21)

- Changed report ranking to use total score descending. Equal totals share competition positions (1, 2, 2, 4); zero totals remain eligible and absent/incomplete totals remain excluded.
- Added regression coverage for totals versus averages, distinct totals with equal rounded averages, ties, zero and missing totals. Two-set assessments use their existing weighted combined total.
- Existing report snapshots retain their recorded positions. Regenerate draft reports or use the authorized correction workflow for reports under review/published when recalculation is required.
- No migration or dependency changes. Validation: all 344 tests pass; system and migration-drift checks pass.
- Next milestone: deploy apps/academics/grading.py to Namecheap, run the production system check, restart the Python application, and verify newly generated report positions. The hosted grade-range correction remains separate and pending.

## Hosted grading correction (2026-10-21)

- Added an audited management command with preview-by-default, explicit assessment/current-scheme/administrator selection, transactional writes, and rejection of closed assessments or any generated reports. Correction creates a separate numeric grading version, preserving marks, old schemes, aggregate settings and divisions.
- Added the school's nine supplied bands as deployment JSON; the calculator remains configurable. Grade points use the corresponding 1–9 scale.
- Added regression tests for preview rollback, correct grade boundaries, mark/history preservation, stale retries, authorization, report/closed guards and rollback on errors.
- Namecheap instructions cover preview, apply, restart and verification. No migrations or dependencies. Hosted execution remains pending; assessments with existing reports need a separate correction workflow.
- Next milestone: deploy the package and preview assessment 9 against hosted scheme 2 before applying; verify saved grades on reload.
- Validation: all 348 tests pass; Django system, migration-drift and diff checks pass.

## Independent Islamic Studies enrollment (2026-10-25)

- Added Main/Islamic Studies programme to enrollment, with independent current-placement uniqueness and date-overlap validation. New Islamic enrollment requires religion Islam at form and transactional service/model validation. One student account and permanent registration number remain.
- Student enrollment forms, search filters and staff/parent history show programme. Main and Islamic classes/streams can differ. Teachers, class-teacher comments, marks rosters, assessment visibility, report context and rankings follow the relevant placement; ordinary fees and section counts remain based on Main enrollment.
- Promotion batches select a programme. Islamic promotion/repetition creates Islamic enrollment only and preserves Main enrollment and overall student status.
- Added schema/data migrations retaining original Main enrollments and creating matching Islamic history only for recorded Islamic marks/reports. All report versions/snapshots and mark values survive; submitted/approved sheet enrollment references are remapped. Former class teachers retain prior access as separate programme assignments, which administrators should review.
- Students with no Islamic results require an explicit placement. Already-assessed class mistakes need a reviewed academic correction rather than reassignment of preserved history. Nursery grading/report changes are outside this milestone.
- Validation: all 355 tests in the full suite pass; the subsequent same-class isolation regression also passes (8 placement tests). Django system and migration-drift checks pass. Local database backed up and all four migrations applied successfully. Browser visual review and hosted verification remain pending.
- Next milestone: stage and deploy the Namecheap Islamic placements package using NAMECHEAP_ISLAMIC_PLACEMENTS_UPDATE.md, run migrations, review migrated placements/teachers, and assign missing Islamic classes before marks entry.

## Baby and Middle nursery progress reports (2026-10-29)

- Completed exam-based progress entry: assigned teachers select a learning area and enter each learner's level and observation. Partial drafts are allowed; submission, approval, closing and report generation enforce complete observations for assessed learners. Absence remains explicit.
- Nursery reports snapshot observations and illustration choices, omit the separate class-teacher comment/signature step, and go directly to headteacher review with a deterministic comment summarising recorded progress levels. Approval and publication remain explicit. Corrections use the existing administrator exam-correction workflow.
- Added configurable learning-area cartoons, matching HTML/print and PDF output, and a nursery-only grading scheme option that does not replace default section grades. Existing numeric and historical reports remain unchanged.
- Added migrations academics 0010 and 0011 and the idempotent setup_nursery_progress command. Local migrations applied. This local database currently has no Baby/Middle classes; no class placements or existing assessments were changed.
- Validation: all 364 tests pass, including eight new nursery tests; Django check and makemigrations --check pass. The generated one-page, eight-area sample PDF was rendered and visually inspected.
- Next milestone: configure Baby/Middle classes, teaching assignments and exams using NURSERY_PROGRESS_REPORTS.md; perform staff acceptance testing and deploy the migrations, application files and static assets to Namecheap.

## Hosted Top missing grades repair (2026-10-29)

- User confirmed hosted assessment 18 (Top / Islamic Studies / Mid Term) has no grading scheme, is open and has no reports. Top must use Primary grading.
- Extended correct_assessment_grades with --source-scheme and expected-scheme 0 to copy a confirmed active numeric source into the target section, retaining bands, points and compatible aggregation/divisions. Required subjects from another section cause a clear rejection. All marks and other assessment links are preserved; the change is transactional and audited, with rollback preview by default.
- Prepared an isolated command-only deployment package and NAMECHEAP_TOP_GRADING_FIX.md, compatible with the existing hosted models and independent of the nursery changes.
- Validation: all 368 tests pass, including preview rollback, missing-link repair across sections, stale retry, source validity and report guards. Django check, migration-drift and diff checks pass.
- Next milestone: identify the actual hosted Primary source scheme, upload the command, preview and apply the repair to assessment 18, then verify grades on the hosted marks page. No hosted mutation has been performed locally.

## Baby / Lillies roster import (2026-10-30)

- Added import_student_roster, a preview-first atomic management command for the supplied CSV layout. It uses normal student registration, guardian linking, numbering and enrollment services, with explicit administrator/year/section/class/stream arguments.
- User explicitly authorised temporary DOB 2026-01-01 for all students and retaining the CSV guardian relationships. The importer records temporary DOB and correction notes in each student's audit trail, preserves full-name order, separates slash-listed guardians, preserves shared contacts without guessing phone ownership, and marks missing surnames as not supplied.
- Apply requires the previewed CSV SHA-256. Existing name-token matches, duplicate rows, ambiguous guardians, invalid dates or wrong placements stop the whole batch; re-imports cannot silently duplicate matching students. No accounts or Islamic placements are provisioned.
- Reviewed source contains 34 students and 40 guardian-name entries. All 34 passed a full isolated database preview with zero records retained. Two source rows (27 and 29) have unusual phone lengths retained for correction.
- Validation: all 375 tests pass, including seven importer regressions; system and migration-drift checks pass. No schema changes. Prepared command-only deployment package and NAMECHEAP_STUDENT_ROSTER_IMPORT.md; private CSV excluded from the package.
- Next milestone: run the hosted preview for the actual Baby/Lillies placement, confirm printed target and potential existing matches, then apply using the approved file hash. Hosted import has not been performed locally. Administrator must subsequently correct temporary DOBs, incomplete guardian names and contact ownership. Supplied admission/enrollment date is 2026-10-30 and will exclude earlier exams unless corrected with factual dates.

## Middle Class roster import (2026-10-30)

- Extended import_student_roster to accept optional Class/Stream columns, the supplied RelationShip header spelling, and an explicit --admission-date for missing CSV dates. Existing Baby CSV remains supported.
- Stream is selected per row; class/stream overrides are checked against source placement. Source row numbers may repeat across streams; audit/output source labels include stream. All stream configuration is checked before registration writes.
- User confirmed 2026-10-30 admission/enrollment, with the previously authorised temporary 2026-01-01 birth date and unchanged relationships. Source has 25 students: Daises 14, Lavenders 11. Exact supplied spellings are retained.
- Validation: actual source passed an isolated full registration preview with zero retained students; all 378 tests pass, including three new multi-stream/default-date regressions. Django system and migration checks pass. No schema changes.
- Prepared namecheap-middle-roster-import-20261030.zip and NAMECHEAP_MIDDLE_ROSTER_IMPORT.md; private CSV is excluded. Next milestone: ensure hosted Middle/Daises/Lavenders exist, run hosted preview, apply reviewed file hash and verify each stream. No hosted write performed locally.


## Baby and Middle import reference (2026-10-30)

- Added STUDENT_ROSTER_IMPORT_REFERENCE.md covering source preparation, authorised data defaults, importer implementation/service reuse, exact cPanel paths and commands, package versions, troubleshooting, tests and future maintenance. Linked it from both deployment guides.
- Hosted evidence confirms successful Baby (34) and Middle (25: Daises 14, Lavenders 11) previews. Lillies was configured after the initial missing-stream error. Final apply success output has not been supplied; preview numbers alone are not treated as proof of committed imports.
- Added a read-only audit-hash verification procedure to distinguish committed records from rolled-back previews without repeating an import or exposing student contacts in output.
- Documentation-only change; checked links, command/file references and whitespace. Historical test results are labelled as such; application tests were not rerun.
- Next milestone: confirm hosted apply completion using final success output and the documented audit check, then correct authorised temporary birth dates and flagged guardian/contact details.


## Director of Studies role (2026-10-31)

- Added DOS as a distinct staff role, selectable by administrators, with its own dashboard and academic navigation. Existing Headteacher permissions are unchanged.
- Enabled full academic structure, teacher profiles/allocations, subjects, assessments, grading, marks/review, reports/approval/publication/corrections and promotions. Student academic records are readable; account and guardian administration remain restricted.
- Financial endpoints and services remain inaccessible to DOS. School profile editing, including currency and fee-clearance policy, remains administrator-only; academic structure and current period have a separate permission helper.
- Added accounts migration 0006 and applied it locally. No hosted deployment or account provisioning performed. Usage and deployment notes are in DOS_ROLE.md.
- Validation: all 382 tests pass, including DOS page access, financial/account denial, school policy service protection, report lifecycle and promotion history. Updated existing exhaustive role matrices for DOS. Django check, migration-drift and whitespace checks pass.
- Next milestone: deploy the application and accounts migration to hosting, restart, and assign the Director of Studies role to the intended staff account.


## DOS manual hosting update (2026-10-31)

- User chose a manual update after hosting access was unavailable. Prepared artifacts/namecheap-dos-update-20261031.zip and NAMECHEAP_DOS_UPDATE.md. No hosted writes performed.
- Isolated DOS changes against deployed Islamic placements baseline a57248a, excluding unfinished nursery work and leaving roster/grade-repair commands untouched. Package contains 21 application files plus documentation and read-only hash preflight.
- All 360 isolated baseline tests, Django checks and migration-drift checks pass. ZIP integrity and baseline/mismatch/already-installed preflight paths verified.
- Next milestone: upload to a private staging folder, run compatibility check, back up hosted code/database, copy update, run accounts migration 0006, restart and verify DOS access.


## Nursery learning-area comments only (2026-11-16)

- Removed the newly added overall class-teacher comment step at the school's request. Baby/Middle teachers continue entering observations for their assigned learning areas on the progress sheets.
- Nursery reports go directly from generation to headteacher/DOS review, then approval and publication. Nursery HTML/print/PDF omit the overall class-teacher comment; other report types retain their existing workflow.
- No database migration or changes to saved records are needed.
- Verification: all 382 tests pass; Django system and migration-drift checks pass.
- Next milestone: review the learning-area-only nursery report with school staff before deployment.

## Namecheap nursery deployment package (2026-11-16)

- Prepared artifacts/namecheap-nursery-update-20261116.zip with 21 application files, academics migrations 0010/0011, nursery illustrations, setup instructions and a read-only compatibility checker. Targets the Islamic placements plus DOS release baseline; preserves independent roster/grade-repair commands.
- Nursery reports retain learning-area observations only and go directly to headteacher/DOS review.
- Verified package integrity, baseline/already-installed compatibility, mismatch rejection, and reconstructed application parity with the locally tested tree (excluding independent commands). Local full suite: 382 tests passed.
- Next milestone: upload and run the hosted compatibility check, back up, apply migrations/static collection, restart, configure nursery assignments and perform staff acceptance checks using NAMECHEAP_NURSERY_UPDATE.md. No hosted writes performed.

## Existing report aggregation correction (2026-11-25)

- Hosted read-only output confirmed assessment 25 uses scheme 13 with aggregation disabled; current Primary scheme 23 enables all-subject aggregation and has divisions I–U.
- Added enable_report_aggregation: preview by default, explicit expected/target schemes, administrator authorization, same-section numeric configuration and unchanged grade-band/point checks, per-report result validation, atomic audited correction revisions and preserved historical snapshots/marks. Uses the existing returned-sheet review workflow.
- Packaged the command and hosted instructions in output/namecheap-report-aggregation-fix.zip. No live changes performed.
- Verification: all 385 tests pass; Django system checks, migration-drift check and diff checks pass.
- Next milestone: upload package, preview assessment 25 with schemes 13 -> 23, review output, back up and apply; resubmit/review sheets, close assessment, regenerate and review new report revisions before publication.

## Resume existing aggregation correction drafts (2026-11-25)

- Hosted output showed assessment 25 already closed with empty version-2 correction drafts 492–496, preserving original review reports 315–319. The initial command correctly refused this previously unsupported state without saving changes.
- Updated the command to reuse a complete set of valid empty correction drafts, preserving their IDs, reasons and previous versions and leaving the assessment closed. Mixed states and invalid correction histories are rejected. Sheet review and report generation remain enforced by the normal workflow.
- Rebuilt and verified output/namecheap-report-aggregation-fix.zip and updated hosted instructions.
- Verification: focused tests pass; full Django test runner reports all 387 tests OK; system and migration-drift checks pass. PowerShell's redirected test invocation reported exit 1 despite the test runner's OK result.
- Next milestone: re-upload the updated package, preview and apply schemes 13 -> 23 for assessment 25, then generate the existing version-2 drafts and review their aggregates/divisions. No live writes performed locally.

## Islamic End-Term single-set correction (2026-11-25)

- User confirmed Islamic End-Term assessments 28–32 (P.1–P.5) should use one set; teachers entered Set One under the mistaken two-set configuration.
- Added convert_islamic_single_set with preview-by-default, explicit assessment batch, administrator authorization and all-or-nothing transactions. Requires open two-set Islamic assessments without reports; rejects Set Two/non-Set-One marks or sheets. Preserves marks/absence values and IDs, moves set links, increments revisions, audits prior sheet snapshots and returns sheets for fresh review. Single-set scores count at 100%; shared type defaults and grading remain unchanged.
- Packaged command and deployment instructions in output/namecheap-islamic-single-set-fix.zip and verified archive contents.
- Verification: all 391 tests pass, including score-preserving report generation, absence, batch/audit rollback, preview and authorization/data guards; system, migration-drift and diff checks pass.
- Next milestone: upload package, preview 28–32, inspect counts, then back up and apply. Teachers review/resubmit single-set sheets before normal approval, closing and report generation. No hosted changes performed locally.


## Local documentation organization (2026-11-25)

- Preserved and moved 18 root guides into docs/architecture, docs/requirements, docs/guides, docs/imports and docs/deployment. Added docs/README.md and repaired relative links. Root README.md, AGENTS.md and DEVELOPMENT_PLAN.md remain in place.
- Removed 14 obsolete root test logs. Kept release archives, historical package snapshots, student review records, runtime files and local data.
- Validation: documentation links and preserved guide contents checked; Django system check passed.
- Next milestone: continue hosted Islamic single-set conversion verification using docs/deployment/NAMECHEAP_ISLAMIC_SINGLE_SET_FIX.md.
