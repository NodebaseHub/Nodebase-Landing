# GA4 Measurement Plan: nodebasehub.com (Field Notes v3)

Property: G-WK983SLBZX · Version 1.0 · 2026-12-11 · Code: `templates/site.js`, `templates/join.js`

## 1. Questions this answers

| JT's question | Where to look in GA4 | Built on |
|---|---|---|
| Is search traffic growing? | Reports › Acquisition › Traffic acquisition, filter **Session default channel group = Organic Search**; Search Console report (after linking, step 4 below) | Automatic page_view + Search Console |
| Which pages do people land on from Google? | Reports › Engagement › Landing page | Automatic |
| How long do people stay on each page? | Reports › Engagement › Pages and screens › **Average engagement time** (time the tab was actually in view); plus our `time_on_page` milestones (10 / 30 / 60 / 120 / 300 s) | Automatic + `time_on_page` |
| How far do they scroll? | Events › `scroll_depth` by **percent_scrolled** (25 / 50 / 75 / 90) and page_type | `scroll_depth` |
| What do they actually look at? | Events › `pick_view` by cafe_name, recommender, area; `area_view` by area; `gathering_view` | IntersectionObserver |
| Do they browse **by location or by people**? | `browse_mode_start` by **browse_mode** (people / location): first choice each visit. Also every click carries browse_mode. Content group **People** vs **Places** compares the page types. | `browse_mode_start`, `content_group` |
| What do they click? | Every click is an event (table below). Links to other websites: Enhanced Measurement `click` (outbound) | `site.js` |
| Which ad brings WhatsApp joins? | `whatsapp_join_click` with **location = join_page**, broken down by **ad_code** (= utm_content) and Session campaign | `/join` page |

## 2. Context sent with every event

| Parameter | Values | Why |
|---|---|---|
| `content_group` | Home, People, Places, Gatherings, About, Contact, Legal, Join | Built-in GA4 dimension "Content group": compare whole sections of the site |
| `page_type` | home, curators, curator, picks, gatherings, about, contact, privacy, notfound, join | Split any event by page type |
| `page_lang` | en, zh | EN vs 繁中 behaviour |
| `curator_name` | e.g. Jamie | On a curator page: whose page it is. On a click event: the curator clicked |
| `link_location` | header, footer, hero, latest, people, how, gath, h-&lt;area&gt;, trail, more, join-… | Which part of the page was clicked or seen |

## 3. Events

v2.2 names are kept unchanged so history continues (ADR-006).

| Event | When | Key parameters | Status |
|---|---|---|---|
| `whatsapp_join_click` | Any WhatsApp join button, and every visit to /join | location, curator_name, ad_code, utm_campaign, utm_source | v2.2 name · **mark as Key event** |
| `cafe_card_click` | Click on a café card or curator entry | cafe_name, recommender, area, browse_mode=cafe | v2.2 name |
| `get_directions_click` | "Open in Google Maps" on a pick | cafe_name, recommender | v2.2 name · mark as Key event |
| `curator_profile_click` | Click on a curator name or chip | curator_name, browse_mode=people | v2.2 name |
| `discovery_directions_click` | Café link on a gathering | cafe_name, section | v2.2 name |
| `scroll_depth_90` | 90% scrolled | page | v2.2 name |
| `map_loaded` | Community map loaded (Picks page) | | v2.2 name |
| `scroll_depth` | 25 / 50 / 75 / 90% scrolled, once each | percent_scrolled | new |
| `time_on_page` | Tab visible for 10 / 30 / 60 / 120 / 300 s | seconds | new |
| `pick_view` | A pick is 60% on screen (once per pick per page) | cafe_name, recommender, area | new |
| `area_view` | An area section on Picks comes on screen | area | new |
| `area_jump_click` | Area chip on Picks | area, browse_mode=location | new |
| `browse_mode_start` | First people/location choice in a visit | browse_mode, via | new |
| `nav_click` | Main menu | nav_item, browse_mode | new |
| `internal_link_click` | Any other link within the site | link_url, link_text | new |
| `email_click` | Email link | | new |
| `language_switch` | EN ↔ 繁 | to | new |
| `gathering_view` | A gathering comes on screen | gathering | new |
| `cafe_owner_contact_click` | "Message JT on WhatsApp" on Contact | | new |
| `menu_open` | Mobile menu opened | | new |

Visits to previews and local tests are not sent: tracking only runs on nodebasehub.com.

## 4. JT's one-time GA4 admin setup (about 10 minutes)

1. **Custom dimensions.** Go to Admin › Data display › Custom definitions › Create custom dimension (scope **Event**). Create one for each of these: `page_type`, `page_lang`, `curator_name`, `cafe_name`, `recommender`, `area`, `browse_mode`, `link_location`, `percent_scrolled`, `seconds`, `nav_item`, `location`, `ad_code`, `gathering`. Use the same text for the name and the parameter. GA4 only shows a parameter in reports once it's registered, and it's never back-filled, so do this **before launch**.
2. **Key events.** Go to Admin › Data display › Events, and mark `whatsapp_join_click` and `get_directions_click` as key events. The events appear in this list after their first live hit, so you may need to come back to it a day after launch.
3. **Enhanced Measurement.** Go to Admin › Data streams › web stream. Keep Enhanced Measurement **on**: page views, outbound clicks, site search and form interactions. Its own "scroll" event duplicates ours at 90%, which does no harm.
4. **Search Console.** Verify nodebasehub.com as a Domain property in Google Search Console, then submit `https://nodebasehub.com/sitemap.xml`. Then link it in GA4 under Admin › Product links › Search Console links. That adds the Queries and Google organic search reports.
5. **Data retention.** Go to Admin › Data collection › Data retention and set it to **14 months**. The default is 2 months, which is too short to see SEO growth.
6. **Exclude your own visits.** Two layers, use both:
   - **Every device (phone included): one tap.** On each phone, laptop and browser you use, open `https://nodebasehub.com/?notrack=1` once. That device is then never counted. The setting stays until you clear the browser's site data. To undo it, open `?notrack=0`. Repeat on each browser, because Chrome and Safari keep separate settings.
   - **Home Wi-Fi: IP filter.** Google "what is my IP" while on home Wi-Fi. In GA4, go to Admin › Data streams › web stream › Configure tag settings › Show more › Define internal traffic › Create, and enter that IP with the rule "IP address equals". Then go to Admin › Data collection and modification › Data filters › Internal traffic, set it to **Active** and save. Home IPs can change, so check this every few months.
   - An IP filter does **not** work for a phone on mobile data. The carrier changes the phone's IP all the time and shares it with other users, so blocking it could also block real visitors. That's why the phone uses the one-tap opt-out instead.

## 5. Ads → WhatsApp joins

Ad URL format: `https://nodebasehub.com/join?utm_source=facebook&utm_medium=social&utm_campaign=2026-12_coffeerun&utm_content=<ad code>` (for Instagram, use `utm_source=instagram`).

`/join` records `whatsapp_join_click` with location=join_page and ad_code, then opens the group about 1.5 s later. It also shows a "Tap to join" button and is noindex.

To read the results, open an Exploration with the dimensions Session campaign, Session source and **ad_code**, and the metric Event count where the event is whatsapp_join_click.

**Limit:** this counts taps that open WhatsApp, not actual joins. Compare it with the group's member count each week.
