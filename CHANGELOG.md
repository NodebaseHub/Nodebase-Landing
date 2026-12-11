# Changelog — nodebasehub.com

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
