# 5-Minute MVP Demo Script — Public Website & Member Acquisition (Student B)

**Goal:** Demonstrate a complete visitor-to-member journey, editor content workflow, privacy/spam controls, SEO/accessibility, and automated test stability in ~5 minutes.

## 0:00 – 0:45 | Introduction & Homepage (Member Acquisition)
- Open `http://localhost:8000/`.
- Briefly introduce the project: *Slovenská poľovnícka komora* MVP built with Django, PostgreSQL, Tailwind CSS, and Docker Compose.
- Point out the mission overview, benefits, latest published news, and the primary *"Stať sa členom"* CTA (reachable in 1–2 clicks from the homepage).
- Show responsive mobile layout briefly via browser DevTools (375px) and open/close the mobile menu.

## 0:45 – 1:45 | Core Pages & Articles Editorial Workflow
- Navigate to **O nás** (`/about/`), **Ako vstúpiť** (`/how-to-join/`), and **FAQ** (`/faq/`).
- Open **Aktuality** (`/news/`): demonstrate category filtering and open a published article detail page.
- Highlight the social share links (Facebook, LinkedIn, Email) and click *"Kopírovať odkaz"* (`Skopírované ✓`).
- **Draft RBAC demo:** Open Django Admin (`/admin/public_site/article/`), show a `DRAFT` article:
  - Open its URL while logged in as editor → yellow preview banner (*NÁHĽAD ROZPRACOVANÉHO ČLÁNKU*).
  - Open the same URL in an Incognito window → `HTTP 404` (unpublished content protected server-side).

## 1:45 – 2:45 | Regional Representatives & Volunteer Form
- Open **Zástupcovia** (`/representatives/`): filter representatives by region (e.g., *Nitriansky kraj*).
- Mention that all dev contacts are synthetic (`*.demo@example.sk`) and inactive entries are hidden automatically.
- Open **Dobrovoľníctvo** (`/volunteer/`):
  - Try submitting without the GDPR consent checkbox → show validation error.
  - Check consent and submit valid data → show confirmation message.
  - Open Django Admin → `Volunteer enquiries` to show the private submission saved with status `NEW` and read-only fields.

## 2:45 – 3:45 | Membership Interest & Student A Integration
- Open **Nezáväzný dopyt k členstvu** (`/membership-interest/`).
- Submit a sample pre-registration enquiry and show it stored privately in Admin (`Membership enquiries`).
- Click the direct handoff buttons to Student A's modules:
  - **Kalkulačka poplatkov** (`/membership/calculator/`)
  - **Vytvoriť členský účet** (`/accounts/register/`)
  - **Podať online prihlášku** (`/membership/apply/`)
- Emphasise: no duplicate user registry; single configurable `MEMBERSHIP_REGISTER_URL` handoff.

## 3:45 – 4:30 | SEO, Accessibility & Automated Tests
- Press `Tab` on the homepage to show the keyboard *"Preskočiť na hlavný obsah"* skip link.
- Open `/robots.txt` and `/sitemap.xml` (showing published articles included and drafts excluded).
- Show footer social channels (Facebook, Instagram, YouTube — zero third-party API dependencies).

## 4:30 – 5:00 | Test Suite & Handover Wrap-up
- Switch to terminal and run: `docker compose exec web python manage.py test` → highlight **54 tests — OK**.
- Briefly mention handover docs in `docs/` (ER model, ADRs, OWASP/GDPR checklist, manual checklist, AI log).