# Membership & Member Portal Data Model (Student A Scope)

This document defines the Entity-Relationship (ER) model and data dictionary for the `membership` module owned by **Student A**. It strictly follows **Section 2 (In scope — MUST deliver)** and **Section 6 (Coordination with Student B)** of the assignment specification, avoiding over-collection of personal data and maintaining a single unified authentication model (`accounts.User`).

---

## 1. Entity-Relationship Diagram (Mermaid)

The diagram and the dictionary below describe the models exactly as implemented in `src/accounts/models.py` and
`src/membership/models.py` (migrations `membership/0001` and `0002`). Field names are the real column names.

```mermaid
erDiagram
    USER ||--o| MEMBER_PROFILE : "has"
    USER ||--o{ CONSENT_RECORD : "grants"
    USER ||--o{ MEMBERSHIP_STATUS_HISTORY : "changed_by (staff)"
    USER ||--o{ PAYMENT_RECORD : "recorded_by (staff)"
    USER ||--o{ PAYMENT_STATUS_HISTORY : "changed_by (staff)"

    MEMBER_PROFILE ||--o{ MEMBERSHIP_STATUS_HISTORY : "tracks"
    MEMBER_PROFILE ||--o{ FEE_QUOTE : "receives"
    MEMBER_PROFILE ||--o{ PAYMENT_RECORD : "owes"

    FEE_RULE ||--o{ FEE_QUOTE : "calculates (frozen, PROTECT)"
    FEE_QUOTE |o--o{ PAYMENT_RECORD : "settled_by"
    PAYMENT_RECORD ||--o{ PAYMENT_STATUS_HISTORY : "audit trail"

    USER {
        bigint id PK
        string username UK
        string email UK
        string password "Django hash"
        string first_name
        string last_name
        string role "member | secretariat | editor | admin"
        boolean is_active
        datetime date_joined
    }

    MEMBER_PROFILE {
        bigint id PK
        bigint user_id FK "UK, one profile per user"
        string member_number UK "HA-<year>-<id>, set on first activation"
        string member_type "hunter | non_hunter (staff-verified)"
        string phone
        string street_address
        string city
        string postal_code
        string hunting_licence_number "optional (staff-verified)"
        date licence_valid_until "optional, eligibility (staff-verified)"
        date insurance_valid_until "optional, eligibility (staff-verified)"
        string status "applicant | active | expired | suspended"
        date valid_from "nullable"
        date valid_until "nullable; required for active"
        datetime created_at
        datetime updated_at
    }

    MEMBERSHIP_STATUS_HISTORY {
        bigint id PK
        bigint member_id FK
        string previous_status "empty for the first entry"
        string new_status
        bigint changed_by_id FK "nullable"
        string note
        datetime changed_at
    }

    FEE_RULE {
        bigint id PK
        string version UK "e.g. 2026-v1-sample"
        string name
        decimal base_fee_hunter
        decimal base_fee_non_hunter
        decimal insurance_addon_fee
        decimal reduced_discount_amount
        string currency "EUR"
        boolean is_active "used for new quotes"
        boolean is_placeholder "sample amounts"
        date effective_from
        datetime created_at
    }

    FEE_QUOTE {
        bigint id PK
        bigint member_id FK
        bigint fee_rule_id FK "PROTECT"
        string rule_version_snapshot
        string member_type_snapshot
        decimal base_amount
        boolean include_insurance
        decimal insurance_amount
        boolean apply_reduced_rate
        decimal discount_amount
        decimal total_amount
        string currency
        string placeholder_label
        datetime created_at
    }

    CONSENT_RECORD {
        bigint id PK
        bigint user_id FK
        string purpose "membership_processing"
        string consent_version "e.g. 2026-v1-demo"
        text consent_text_snapshot
        boolean accepted
        datetime accepted_at
    }

    PAYMENT_RECORD {
        bigint id PK
        bigint member_id FK
        bigint quote_id FK "nullable, SET_NULL"
        string status "pending | paid | overdue | cancelled (current)"
        decimal amount
        string currency
        string reference
        date payment_date "nullable"
        bigint recorded_by_id FK "last staff user, nullable"
        string notes
        datetime created_at
        datetime updated_at
    }

    PAYMENT_STATUS_HISTORY {
        bigint id PK
        bigint payment_id FK
        string previous_status "empty for the first entry"
        string new_status
        bigint changed_by_id FK "nullable"
        string note
        datetime changed_at
    }
```

---

## 2. Data Dictionary

### 2.1 `accounts.User`
Owned by Student A and shared across the project (Student B does not create another user model).
- `username`, `first_name`, `last_name` (`CharField`): standard identity fields from `AbstractUser`.
- `email` (`EmailField`, unique): used for sign-in (e-mail or username) and notifications.
- `role` (`CharField`, choices): `member` (default), `secretariat`, `editor`, `admin`; checked on the server by
  `accounts.permissions` (`role_required`, role mixins). Superusers pass every role check.

### 2.2 `membership.MemberProfile`
Only what the application, the fee quote, the member card and the eligibility check need.
- `user` (`OneToOneField` → `User`, `CASCADE`, related name `member_profile`).
- `member_number` (`CharField`, unique, nullable): `HA-<year>-<id>`, generated by `transition_member_status()` when the
  member first becomes *active*; shown on the card.
- `member_type` (`CharField`): `hunter` / `non_hunter`; selects the base fee.
- `phone`, `street_address`, `city`, `postal_code` (`CharField`): contact data, editable by the member.
- `hunting_licence_number` (`CharField`, optional), `licence_valid_until`, `insurance_valid_until` (`DateField`,
  optional): inputs of `check_eligibility()`. A licence date requires a licence number.
- **Staff-verified fields:** `member_type`, `hunting_licence_number`, `licence_valid_until` and `insurance_valid_until`
  can be changed by the member only while the status is *applicant*; afterwards only the secretariat changes them
  (back office, *Verified Membership Data*). See ADR-0008.
- `status` (`CharField`): `applicant` (default), `active`, `expired`, `suspended`.
- `valid_from`, `valid_until` (`DateField`, nullable): membership period set by the secretariat. *Active* requires
  `valid_until` (forms and `transition_member_status()`).

### 2.3 `membership.MembershipStatusHistory`
Append-only audit trail of lifecycle changes, written by `apply_membership` (first entry) and
`transition_member_status()`. Read-only in the Django admin.
- `member` (FK → `MemberProfile`, `CASCADE`), `previous_status` (empty for the first entry), `new_status`,
  `changed_by` (FK → `User`, `SET_NULL`), `note`, `changed_at` (auto).

### 2.4 `membership.FeeRule`
Database-configured, versioned fee rules; all amounts are sample/placeholder (`is_placeholder=True`).
- `version` (unique), `name`, `base_fee_hunter`, `base_fee_non_hunter`, `insurance_addon_fee`,
  `reduced_discount_amount`, `currency`, `is_active`, `is_placeholder`, `effective_from`, `created_at`.
- The newest active rule (`-effective_from`, `-created_at`) is used for new quotes. ADR-0006.

### 2.5 `membership.FeeQuote`
Frozen snapshot of a calculation; later `FeeRule` changes never alter it.
- `member` (FK), `fee_rule` (FK, `PROTECT`: a rule with quotes cannot be deleted), `rule_version_snapshot`,
  `member_type_snapshot`, `base_amount`, `include_insurance`, `insurance_amount`, `apply_reduced_rate`,
  `discount_amount`, `total_amount`, `currency`, `placeholder_label`, `created_at`.

### 2.6 `membership.ConsentRecord`
Explicit, versioned consent; a new row each time the application form is submitted with consent.
- `user` (FK → `User`), `purpose` (`membership_processing`), `consent_version`, `consent_text_snapshot` (the exact text
  shown), `accepted`, `accepted_at`.

### 2.7 `membership.PaymentRecord`
Manual payment tracking by the secretariat (no payment gateway in the MVP). Holds the **current** state only.
- `member` (FK), `quote` (FK, nullable, `SET_NULL`), `status` (`pending` / `paid` / `overdue` / `cancelled`),
  `amount` (> 0), `currency`, `reference`, `payment_date` (set to today when marked *paid* without a date),
  `recorded_by` (last staff user who recorded or changed it), `notes`, `created_at`, `updated_at`.

### 2.8 `membership.PaymentStatusHistory`
Append-only audit trail of payment statuses (ADR-0008), written only through `record_manual_payment()` and
`change_payment_status()` (back office, Django admin, demo seed). Read-only in the Django admin.
- `payment` (FK → `PaymentRecord`, `CASCADE`), `previous_status` (empty for the first entry), `new_status`,
  `changed_by` (FK → `User`, `SET_NULL`), `note`, `changed_at` (auto).
- Migration `0002` backfills one starting row for payments recorded before the table existed.

---

## 3. Data Privacy, Self-Service Export & Deletion Handling (MVP Scope)

1. **Data Minimisation**: Only fields directly required for the application, fee quote, digital card, and eligibility check are stored. Synthetic data is used across all environments.
2. **Member Data Export**: Authenticated members can view their own profile, consent records, quotes, status history and payments on *My membership* and export them as JSON (`/membership/export-data/`), including the status history of each payment.
3. **Deletion Request Procedure (Documented for MVP)**:
   - Because active memberships and manual payment records carry administrative/accounting audit trails, self-service hard deletion is not automated in the MVP.
   - When a member requests account deletion, a secretariat/admin user verifies whether open financial obligations exist, exports an archive if required, and anonymises personal fields (`first_name`, `last_name`, `email`, `phone`, `street_address`, `city`, `postal_code`, `hunting_licence_number`) while deactivating `accounts.User.is_active = False` or deleting the `MemberProfile` record if the user was only an unapproved `applicant`.