# Manual Test Checklist — Public Website & Member Acquisition (MVP)

**Scope:** Student B (`public_site`) & Integration with Student A (`accounts`, `membership`)  
**Environment:** Local Docker Compose (`http://localhost:8000`) with seeded synthetic data.

## 1. Core Public Pages & Navigation
- [ ] **Homepage (`/`):** Clearly explains the association's mission, membership benefits, and shows a visible *"Stať sa členom"* CTA within 1 click.
- [ ] **Two-click registration rule:** From `/`, a first-time visitor reaches `/how-to-join/`, `/membership-interest/`, or `/membership/apply/` within 2 clicks.
- [ ] **Core pages load (`200 OK`):** `/about/`, `/how-to-join/`, `/faq/`, `/news/`, `/representatives/`, `/volunteer/`, `/membership-interest/`.
- [ ] **FAQ visibility:** Published FAQs appear on `/faq/` in `display_order`; unpublished FAQs remain hidden.
- [ ] **Mobile responsiveness:** Tested at 375px width (DevTools) — header collapses into burger menu (`#mobile-menu-btn`), cards stack cleanly, no horizontal overflow.

## 2. Articles & News Workflow (Editor RBAC)
- [ ] **Create Draft:** Logged in as staff/editor in `/admin/public_site/article/`, create a new article with status `DRAFT`.
- [ ] **Draft security (Anonymous):** Open `/news/<draft-slug>/` in an incognito window → returns `HTTP 404` and does not appear in `/news/` or `/sitemap.xml`.
- [ ] **Draft preview (Authorised):** Open `/news/<draft-slug>/` while logged in as staff/editor → returns `HTTP 200` with yellow preview banner (*NÁHĽAD ROZPRACOVANÉHO ČLÁNKU*).
- [ ] **Publish & Unpublish:** Change status to `PUBLISHED` (bulk action or edit form) → article appears on `/news/`, category filter `/news/category/<slug>/`, and `/sitemap.xml`. Unpublish back to `DRAFT` → disappears from public listing.
- [ ] **Pagination & Filtering:** Verify category tabs filter articles accurately and pagination works when > 6 published articles exist.

## 3. Regional Representatives Directory
- [ ] **Active filtering:** Only representatives with `is_active=True` appear on `/representatives/`.
- [ ] **Deactivation:** Set a representative to `is_active=False` in Django Admin → record and contact immediately disappear from `/representatives/`.
- [ ] **Region filter:** Selecting a specific region in the dropdown filters the directory accordingly.

## 4. Volunteer & Membership Interest Forms (Privacy & Anti-Spam)
- [ ] **Validation & Consent:** Submitting `/volunteer/` or `/membership-interest/` without checking the GDPR consent box fails validation and creates no DB record.
- [ ] **Valid submission:** Submitting with valid fields + consent redirects with a Slovak confirmation message and saves a record with status `NEW`.
- [ ] **Privacy:** Submitted enquiry emails and messages are never displayed on any public page; only authorised staff can review/update status in Django Admin.
- [ ] **Honeypot spam protection:** Populating the hidden `website` input field (via DevTools) causes form validation to reject the submission (`0` records saved).

## 5. Student A Integration & Configurable CTA
- [ ] **Configurable CTA:** Primary *"Stať sa členom"* CTA resolves via `MEMBERSHIP_REGISTER_URL` (fallback `/membership/apply/`).
- [ ] **Seamless handoff:** Clicking links on `/how-to-join/` and `/membership-interest/` cleanly navigates to Student A's `/membership/apply/`, `/accounts/register/`, and `/membership/calculator/`.

## 6. SEO, Accessibility & Social Sharing
- [ ] **SEO endpoints:** `/robots.txt` returns `text/plain` with `Disallow: /admin/` and Sitemap URL; `/sitemap.xml` returns valid XML containing public routes and published articles only.
- [ ] **Open Graph metadata:** View page source (`Ctrl+U`) on an article detail page → `og:title`, `og:description`, `og:type="article"`, and `og:url` are present.
- [ ] **Social & share links:** Footer displays association Facebook/Instagram/YouTube links without third-party API dependencies; article detail page has Facebook, LinkedIn, Email, and working *"Kopírovať odkaz"* button.
- [ ] **Keyboard accessibility:** Pressing `Tab` on `/` reveals *"Preskočiť na hlavný obsah"* (`#main-content`), and all interactive links/buttons display visible focus rings.