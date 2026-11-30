# Handover, Operations, Deployment & Backup Notes

## 1. User & Editor Guide (Django Admin)

Editors and secretariat staff manage public content without modifying code via `/admin/` (requires an authenticated account with `editor`, `secretariat`, or `admin` / `is_staff` permissions).

### Managing Articles & News (`Public Site -> Articles`)
1. **Create Draft:** Click *Add Article*, fill in title, category, summary, body, author byline, and optional cover image URL. Keep status as `Draft`.
2. **Preview Draft:** Save the article and open its public URL (`/news/<slug>/`) while logged in. A yellow preview banner confirms the article is still hidden from anonymous visitors (who receive `HTTP 404`).
3. **Publish / Unpublish:** Use the status dropdown or bulk actions (*Publish selected articles* / *Unpublish selected articles*) in the Article list. Published articles immediately appear in `/news/` and `/sitemap.xml`.

### Managing FAQs (`Public Site -> FAQs`)
- Add or edit entries and control their order via `display_order`. Toggle `is_published` to show or hide items on `/faq/`.

### Managing Regional Representatives (`Public Site -> Representatives`)
- Add regional coordinators with approved public contact details only.
- Use `is_active` (or bulk activate/deactivate actions) to immediately show or hide a representative on `/representatives/`.

### Reviewing Volunteer & Membership Enquiries
- Navigate to `Public Site -> Volunteer enquiries` or `Public Site -> Membership enquiries`.
- Submitted visitor data is read-only to preserve audit integrity.
- Update the enquiry `status` inline or via bulk actions (`New` → `Contacted` → `Accepted`/`Declined` or `Converted`/`Closed`).

### Configuring the "Stať sa členom" Registration CTA
- The primary registration handoff URL is controlled by a single setting: `MEMBERSHIP_REGISTER_URL` (defined in `config/settings.py` / environment variables, defaulting to `/membership/apply/`).
- Changing this setting updates CTA buttons across the homepage, navigation bar, footer, and `/how-to-join/` without editing templates.

---

## 2. Seed / Demo Data Commands

Run these commands inside the Docker `web` container to populate synthetic development data:

```bash
docker compose exec web python manage.py migrate
docker compose exec web python manage.py seed_membership_demo
docker compose exec web python manage.py seed_articles
docker compose exec web python manage.py seed_representatives