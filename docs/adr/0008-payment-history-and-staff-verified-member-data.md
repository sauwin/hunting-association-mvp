# ADR-0008: Payment Status History and Staff-Verified Member Data

- **Status:** Accepted
- **Date:** 2026-12-01
- **Deciders:** Student A (Membership & Member Portal)

## Context
A review of the MVP against Assignment A found three weak spots in the membership workflow:

1. **Payments had no real audit trail.** `PaymentRecord` stored only the current status and the last user who touched it.
   Changing *pending* to *paid* overwrote the earlier status, although the assignment asks for manual payment statuses
   "with reference/date/amount and audit trail".
2. **Members could change the data the eligibility check trusts.** The application form stayed fully editable after
   approval, so an active member could extend their own licence or insurance date. `check_eligibility()` (used by
   Student B) would then report data that nobody had verified.
3. **"Active" without an end date.** Staff could set the status *Active* without `valid_until`. The back office then
   showed an active member while `check_eligibility()` returned `active: false`.

## Decision
1. **Append-only `PaymentStatusHistory`.** One row per recorded payment and per status change (previous status, new
   status, user, time, note). All writes go through two service functions, `record_manual_payment()` and
   `change_payment_status()`, used by the back office, the Django admin (`PaymentRecordAdmin.save_model`) and the demo
   seed. Posting the current status again writes nothing. Migration `0002` backfills one starting row for payments that
   existed before. History rows are read-only in the Django admin (the same now applies to `MembershipStatusHistory`);
   only a superuser may delete one, for the rare case where an erasure request requires deleting a whole member.
2. **Staff-verified fields are locked after approval.** `member_type`, `hunting_licence_number`, `licence_valid_until`
   and `insurance_valid_until` become disabled fields in the member's application form once the status is no longer
   *applicant*. Django ignores submitted values for disabled fields, so the lock holds on the server, not just in the
   browser. The secretariat edits these fields in a new *Verified Membership Data* form in the back office.
   Contact data (name, phone, address) stays editable by the member.
3. **Active requires a valid-until date.** The status and quick-add forms reject *Active* without a `valid_until` date
   or with a date in the past; `transition_member_status()` also raises `ValueError`, so no other caller (shell, seed)
   can create the inconsistent state.

## Consequences
- **Positive:** Every payment status a member ever had can be shown, exported (GDPR JSON export) and explained at the
  defence; the eligibility answer for Student B is based on data the secretariat has checked; the back office and the
  eligibility API cannot disagree about whether a member is active.
- **Negative:** One more table and migration. Members must ask the secretariat to update their licence or insurance
  dates, which is more work for staff.
- **Not covered:** changes to the *verified fields* themselves are not logged field by field (only `updated_at`
  changes); a general field-level audit log is left for a later project.
