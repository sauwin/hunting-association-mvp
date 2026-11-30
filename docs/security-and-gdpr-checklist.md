# Security (OWASP Top 10) & GDPR Privacy Checklist

## Part 1: OWASP Top 10 Verification

| Category | Mitigation Implemented in MVP | Status |
| :--- | :--- | :--- |
| **A01: Broken Access Control** | Server-side RBAC enforced via `accounts.permissions` (`@role_required`, role mixins) and `can_preview_drafts()` in `public_site/views.py`. Unpublished articles return HTTP 404 to anonymous visitors. Enquiries are stored privately and viewable only in authenticated Django Admin. | Verified |
| **A02: Cryptographic Failures** | Passwords hashed with Django's built-in PBKDF2/Argon2 password hashers. Secrets (`SECRET_KEY`, `POSTGRES_PASSWORD`) loaded from environment variables (`.env` excluded via `.gitignore`). Production deployment notes enforce HTTPS/TLS. | Verified |
| **A03: Injection** | All database access uses Django ORM parameterised queries (no raw SQL concatenation). Django templates auto-escape all HTML output by default (XSS prevention). | Verified |
| **A04: Insecure Design** | Strict separation between public enquiry forms (`public_site`) and member account/lifecycle system (`accounts`/`membership`). No duplicate user registries. Frozen fee quotes prevent retroactive tampering. | Verified |
| **A05: Security Misconfiguration** | `DEBUG`, `ALLOWED_HOSTS`, and DB credentials externalised via env vars. `/admin/` and `/membership/backoffice/` disallowed in `robots.txt`. | Verified |
| **A06: Vulnerable & Outdated Components** | Minimal pinned dependencies in `requirements.txt` (Django, psycopg, Pillow). No unnecessary third-party social SDKs or client-side trackers. | Verified |
| **A07: Identification & Authentication Failures** | Shared custom `accounts.User` model, Django password validators enforced, brute-force rate limiting implemented on `/accounts/login/`. | Verified |
| **A08: Software & Data Integrity Failures** | Schema changes managed strictly through version-controlled Django migrations. Admin `readonly_fields` protect submitted volunteer and membership enquiries from accidental alteration. | Verified |
| **A09: Security Logging & Monitoring Failures** | Application logs record new volunteer and membership enquiry submissions (ID, region/type — without logging sensitive PII such as emails/phones). | Verified |
| **A10: Server-Side Request Forgery (SSRF)** | Application does not fetch arbitrary user-supplied URLs on the server side. Optional `Article.cover_image` is validated via `URLField` and rendered client-side only by trusted editors. | Verified |

### Additional Web Protections
- **CSRF Protection:** `{% csrf_token %}` included on all `POST` forms (`VolunteerEnquiryForm`, `MembershipEnquiryForm`, auth & membership forms) and enforced by Django `CsrfViewMiddleware`.
- **Spam Mitigation:** Hidden honeypot field (`website`) validated server-side in `clean_website()` on public enquiry forms.

---

## Part 2: GDPR & Privacy Compliance Checklist

- [x] **Data Minimisation:** Public forms (`VolunteerEnquiry`, `MembershipEnquiry`) collect only the minimum required contact fields (name, email, region, optional phone, message). No unnecessary personal identifiers are requested.
- [x] **Explicit Consent:** Both public enquiry forms require an unchecked mandatory `consent_given` checkbox with clear Slovak wording explaining the purpose of processing before submission is accepted.
- [x] **Synthetic Development Data:** All seeded articles, regional representatives (`*.demo@example.sk`), and test users use strictly synthetic data; no real personal data is committed to Git or shared with AI tools.
- [x] **Public Directory Consent Boundary:** `RepresentativeAdmin` includes an `is_active` toggle and explicit help text noting that public contact details may only be published with the representative's permission.
- [x] **No Public Exposure of Private Enquiries:** Automated tests verify that submitted volunteer and membership enquiry emails never appear on public views.
- [x] **Data Subject Rights (Student A Integration):** Authenticated members can export their personal data in JSON format (`/membership/export-data/`) and view GDPR deletion instructions in the member portal.
- [ ] **Pre-launch Legal Sign-off (Association Decision):** Final privacy policy wording, retention periods, and legal consent text must be reviewed and approved by the association before production launch.