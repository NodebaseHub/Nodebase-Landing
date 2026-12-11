# ADR-002: Python standard library plus Pillow only

Status: Proposed (Gate 2) · 11 Dec 2026

**Context:** The build must run on JT's laptop and in Claude sessions with no setup.

**Options considered:** Jinja2 templates; Node image tools.

**Decision:** Templates are Python functions with escaping. Pillow handles image resizing.

**Consequences:** One dependency. Templates are a bit more verbose.
