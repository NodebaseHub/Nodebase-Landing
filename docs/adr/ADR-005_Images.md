# ADR-005: Responsive images built at deploy time

Status: Proposed (Gate 2) · 11 Dec 2026

**Context:** 49 MB of images are in the web root today, some over 5 MB.

**Options considered:** Serve originals; Cloudflare Images (paid).

**Decision:** Originals move to assets/photos (not served). The build writes WebP + JPEG at 480/960/1600 px with width/height set and lazy-loading below the fold.

**Consequences:** The build takes about 30 s longer. The original files are kept, so nothing is lost.
