# Changelog — nodebasehub.com

## v3.1.0 (2026-12-11) — typeface C "Index", chosen by JT
- One typeface site-wide: Schibsted Grotesk (self-hosted, 37 KB, replaces 3 font files ~146 KB). Headings 800 weight, tight spacing.
- Dropped the "AI default" recipe: no italic accent words, no coloured em, no mono/uppercase labels, square buttons instead of pills.
- Phone polaroid captions resized so café names aren't cut off.
- Fraunces, Newsreader and Inter files kept in assets/fonts (unused) until JT OKs removal.

## v3.0.1 (2026-12-11)
- Heading font Fraunces -> Newsreader (Fraunces' J dips below the line and read as crooked; Newsreader J sits on the baseline). Self-hosted, Latin subset, 47 KB + 50 KB.
- Contact page: both columns now start on the same line (EMAIL / SEND A MESSAGE labels), form box sized to the form (720 px desktop, 880 px phone) so nothing is cut off or left blank.
- Old Fraunces files kept in assets/fonts (unused) until JT OKs removal.

## 3.0.0-rc.1 — 2026-12-11 (branch redesign/field-notes-v3)
- GA4 measurement plan (docs/GA4-Measurement-Plan.md): page context on every event, scroll 25/50/75/90, visible time on page, pick/area views, people-vs-location browse mode, all link clicks.
- /join ad landing page (whatsapp_join_click with ad_code). Owner opt-out: ?notrack=1.
- Privacy notice rewritten in general terms (no tools or company named).
- JT approved About, Contact, Privacy, 404 copy and Boris's one-liner; "FN Roastery" name kept.

## 3.0.0-beta.1 — 2026-12-11 (branch redesign/field-notes-v3, not live)
Added
- Pages, EN + 繁中: Curators index, Picks (grouped by area, with the community map), Gatherings, About, Contact, Privacy; plus a 404 page.
- Cloudflare files: `_redirects` (every old v2.2 URL → new page, 301), `_headers` (CSP, HSTS, nosniff, referrer, permissions, caching), `sitemap.xml` (with EN/繁中 alternates), clean `robots.txt` (no longer lists hidden pages).
- `content/pages.json` for long-form page copy; `tools/release_check_v3.py` (rebuilds, then checks pages, GA4 events, links, redirects, headers, leaks, positioning words, consent, weight).
- GA4: `gathering_view` (Gatherings page) and `cafe_owner_contact_click` (Contact page); `discovery_directions_click` on gathering café links, as in v2.2.

Changed
- 繁中 contact form: the old Tally form (w5jN9x) no longer exists, so both languages now use the Airtable form.
- Privacy policy rewritten for what the site really uses (GA4, Airtable, Google Maps, WhatsApp) and dated December 2026. Draft for JT's approval.
- No inline styles or scripts anywhere, so the strict CSP holds. Text links have 32 px tap targets.

Known before launch
- About, Contact, Privacy and 404 copy, and Boris's one-liner, are drafts awaiting JT.
- Launch = point Cloudflare at `production/v3` (JT, dashboard).

## 3.0.0-alpha.1 — 2026-12-11 (branch redesign/field-notes-v3, not live)
Direction A "Field Notes" redesign, first build. Live site (production/v2.2) unchanged.

Added
- New static build: `tools/build_site.py` (Python + Pillow) renders `production/v3` from `content/*.json` + `templates/`.
- Home and one page per curator (20 curators), English + 繁中 (42 pages).
- `content/site.json` (site config + all UI text), `content/gatherings.json` (4 gatherings).
- Self-hosted fonts (Fraunces, Inter; ~107 KB) and responsive WebP/JPEG photos (480/960 px).
- SEO: canonical, hreflang (en / zh-HK), Open Graph, JSON-LD (Organization, ProfilePage).
- Picks: Merci Mon Cher and FN Roastery (JT), Mato Coffee & Wine (Boris, new curator). 20 curators / 37 picks.

Changed
- `content/curators.json` migrated to schema v2 (`tools/migrate_v2.py`): slugs, consent flag, districts, added dates, bilingual alt text.
- Area fixes: Casa Iberica and Kactus Koffee → Sheung Wan; Joymore 繁中 → 跑馬地景光街.
- GA4: same 7 event names kept; adds language_switch and gathering_view. Only the live domain reports (previews/local tests don't).

Known gaps (beta)
- Curators index, Picks (+ map), Gatherings, About, Contact, Privacy, 404 pages.
- `_redirects` for all old URLs, `_headers`, sitemap, robots.txt clean-up.
- `tools/release_check.py` and `tools/build_curators.py` still target v2.2 and need updating for schema v2 / v3.
- Boris's descriptor is a draft awaiting JT.
