# ADR-003: Folder URLs, /zh/ prefix, 301 redirects

Status: Proposed (Gate 2) · 11 Dec 2026

**Context:** Current URLs are /cafe-hoppers and /cafe-hoppers-zh. Per-curator pages need clean addresses.

**Options considered:** Keep the -zh.html suffix.

**Decision:** /curators/<slug>/ and /zh/curators/<slug>/, hreflang pairs, and a _redirects file mapping every old URL (with and without .html) to its new home.

**Consequences:** One-off redirect work. A short SEO wobble is possible.
