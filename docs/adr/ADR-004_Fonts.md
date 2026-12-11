# ADR-004: Self-hosted Latin fonts, system fonts for Chinese

Status: Proposed (Gate 2) · 11 Dec 2026

**Context:** The wireframes used Google Fonts. Chinese web fonts are several MB.

**Options considered:** Google Fonts; Noto Sans/Serif TC web fonts.

**Decision:** Fraunces and Inter, Latin subsets, WOFF2, served from the site. 繁中 uses the PingFang HK / Microsoft JhengHei / Noto Sans TC system stack.

**Consequences:** Chinese headings vary slightly by device. No third-party font calls (privacy and speed).
