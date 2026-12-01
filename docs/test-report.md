# Automated Test Report (Student A: Membership module)

This report records the result of the automated test suite and shows which acceptance criteria of Assignment A are
covered by which tests. Behaviour that cannot be checked automatically is covered by the step-by-step
[manual test checklist](manual-test-checklist.md). Endpoint behaviour is described in [`api.md`](api.md).

## 1. How to run

From the repository root with the stack running (`docker compose up`):

```bash
# whole suite (separate throw-away test database, the demo database is not touched)
docker compose exec web python manage.py test

# one app, or one test class
docker compose exec web python manage.py test membership
docker compose exec web python manage.py test membership.tests.EligibilityContractTests

# verbose list of every test
docker compose exec web python manage.py test -v 2
```

Reproducibility from a clean state (what a reviewer should run):

```bash
docker compose down -v
docker compose up --build -d
docker compose exec web python manage.py test
```

## 2. Result

| Run | Environment | Tests | Result | Time |
|-----|-------------|-------|--------|------|
| 2026-11-26 | Docker Compose, PostgreSQL 16, Python 3.12 (recorded in `ai-log.md`, Entry 15) | 54 | OK | not recorded |
| 2026-11-27 | Python 3.13 with SQLite in memory (AI work session; same code, `config.settings` overridden for the database only) | 54 | OK, 0 failures, 0 errors | 12.7 s |
| 2026-12-01 | PostgreSQL 16 (local server, no Docker daemon in the AI session), Python 3.12, packages installed from `requirements.txt` (Django 5.1.15, psycopg2-binary 2.9.13) | 63 | OK, 0 failures, 0 errors | 14.4 s |

The suite contains **63 tests**: 41 for the Student A modules (`accounts`, `membership`, `common`) and 22 for Student B's
`public_site`. The Student A tests are listed in section 3. The 9 tests added on 2026-12-01 cover the review fixes of
ADR 0008 (payment status history, locked staff-verified fields, active needs a valid-until date) and the seed and
notification changes.

### Code coverage (measured with `coverage.py`, 2026-11-27)

Measured again on 2026-12-01. Statement coverage of the application code (migrations, test files and Student B's demo
seed commands excluded; `seed_membership_demo` is now included because it builds the demo accounts through the services):
**95 %** overall (1371 statements, 68 not executed). The Student A files:

| File | Coverage |
|------|----------|
| `membership/views.py` | 96 % |
| `membership/services.py` | 93 % |
| `membership/models.py` | 97 % |
| `membership/forms.py` | 94 % |
| `membership/admin.py` | 96 % |
| `membership/management/commands/seed_membership_demo.py` | 100 % |
| `membership/management/commands/send_renewal_reminders.py` | 91 % |
| `accounts/views.py` | 94 % |
| `accounts/permissions.py` | 94 % |
| `accounts/forms.py` | 96 % |
| `common/notifications.py` | 100 % |

Coverage is a hint about which lines ran, not proof that the behaviour is right; the table in section 4 shows what is
actually asserted.

## 3. Student A tests

| Test class (file) | Tests | What it verifies |
|-------------------|-------|------------------|
| `accounts.tests.AuthenticationFlowTests` | 5 | registration creates a `member` and signs in; login with e-mail and with username; **login rate limiting** after repeated failures; dashboard needs sign-in; password reset request |
| `accounts.tests.RoleAndPermissionTests` | 5 | role helper properties; anonymous users are redirected to sign-in; members blocked from secretariat decorator/mixin; secretariat and admin allowed; editor isolated from member and secretariat areas |
| `common.tests.MigrationDriftTests` | 1 | models and migrations are in sync (`makemigrations --check`) |
| `membership.tests.MembershipModelsAndFeeCalculatorTests` | 6 | fee breakdown with add-ons and discount; **changing a fee rule does not rewrite stored quotes**; default lifecycle and versioned consent; demo seed command; **the seed keeps an edited fee rule**; **demo accounts are created once, only with a password** |
| `membership.tests.MembershipApplicationAndExportViewsTests` | 6 | calculator view shows the sample breakdown; application creates profile, consent, status history, frozen quote and the `application_received` e-mail; application rejected without consent or without licence number; **application saved even if the e-mail fails**; **staff-verified fields locked after approval**; **GDPR JSON export** (with payment status history) |
| `membership.tests.MembershipLifecycleAndCardTests` | 4 | status transition generates the member number and writes history; **the service refuses Active without a valid-until date**; card shows only the MVP fields and can be downloaded; member cannot open another member's card, secretariat can |
| `membership.tests.SecretariatBackOfficeTests` | 9 | member blocked from back-office actions; directory search, filter and pagination; approve application and manage manual payments; **payment status changes kept in the audit trail**; **admin payment change audited, history read-only**; **secretariat updates verified member data, member cannot**; **Active rejected without or with a past valid-until date**; quick-add; **filtered CSV export** |
| `membership.tests.EligibilityContractTests` | 3 | the three examples from `contracts.md`; expiry dates and identifier lookup (username, e-mail, member number); API authentication (401), date validation (400) and role rules (403) |
| `membership.tests.NotificationStubAndRenewalCommandTests` | 2 | shared notification stub (channels, validation); `send_renewal_reminders` dry run and dispatch |

## 4. Acceptance criteria traceability (Assignment A, section 5)

| Acceptance criterion | Automated evidence | Manual evidence (checklist section) |
|----------------------|--------------------|-------------------------------------|
| A new synthetic user can register/apply, receive a fee quote and later sign in to see their status | `test_registration_creates_member_role_and_logs_in`, `test_apply_membership_creates_profile_consent_status_history_and_quote` | 1, 2, 3 |
| Changing a fee rule affects new quotes but does not rewrite stored quotes | `test_changing_fee_rule_does_not_overwrite_existing_frozen_quotes` | 3 |
| A secretariat user can approve an application, set validity dates, record a manual payment and export a CSV | `test_secretariat_can_approve_application_and_manage_manual_payments`, `test_activation_without_or_with_past_valid_until_is_rejected`, `test_secretariat_can_export_filtered_csv` | 6, 7, 8 |
| Manual payment statuses with an audit trail (section 2 of the assignment) | `test_payment_status_changes_are_kept_in_audit_trail`, `test_admin_payment_change_is_audited_and_history_is_read_only` | 7 |
| A member cannot access another member's private data; secretariat-only actions are blocked for a member | `test_member_cannot_access_another_members_card_but_secretariat_can`, `test_member_cannot_access_secretariat_backoffice_actions`, `test_member_blocked_from_secretariat_decorator_and_mixin` | 6, 10 |
| The eligibility function returns `active`, `licenceValid`, `insuranceValid`, `validUntil` for a date, with contract tests | `EligibilityContractTests` (3 tests); inputs protected by `test_staff_verified_fields_are_locked_after_approval`, `test_secretariat_updates_verified_member_data_and_member_cannot` | 6, 9 |
| The member card shows only the MVP fields | `test_member_card_displays_only_mvp_fields_and_supports_download` | 4 |
| Core workflow tests pass from a clean Docker Compose setup | run in section 2 (clean-state commands in section 1); the demo data is idempotent: `test_seed_keeps_an_edited_fee_rule`, `test_seed_creates_demo_accounts_once_when_password_given` | 0 |
| Basic way for a member to view/export their own data | `test_export_my_data_returns_gdpr_json_bundle` | 5 |
| Rate-limited login, server-side role checks (minimum security) | `test_login_rate_limiting_blocks_brute_force`, `RoleAndPermissionTests` | 1, 10 |
| Renewal reminders (scheduled-job stub) | `test_send_renewal_reminders_command_dry_run_and_dispatch` | 11 |

## 5. Known gaps

These are not asserted by automated tests and are therefore checked manually (see the checklist):

- Page layout, navigation and the account menu in the shared header (visual check, desktop and mobile width; checklist section 12).
- The complete password-reset e-mail flow (only the request step is automated; checklist steps 1.7 and 1.8).
- The 2026-12-01 run used PostgreSQL 16 directly, not the Docker image: re-run the clean-state commands of section 1
  before the defence to confirm the full Docker setup (the run of 2026-11-26 was before `requirements.txt` was restored).
- No load, concurrency or penetration testing. The OWASP and GDPR checklists are handled in the security handover documents.
