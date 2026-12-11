# ADR-001: Stay a static site built by a Python script

Status: Proposed (Gate 2) · 11 Dec 2026

**Context:** The site is 10 hand-edited HTML files plus one generated section. The redesign adds about 52 pages in two languages.

**Options considered:** Astro or Eleventy (Node toolchain); Next.js; a hosted CMS such as Webflow.

**Decision:** Extend the existing Python build (tools/build_curators.py) into tools/build_site.py that generates every page from JSON. Output is committed and served by Cloudflare as today.

**Consequences:** No new tooling, accounts or bills, and nothing runs on a server to patch. Templates are plainer than a framework's. Easy to move to Astro later because the content is already in JSON.
