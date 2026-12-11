# ADR-009: Consent enforced by the build

Status: Proposed (Gate 2) · 11 Dec 2026

**Context:** Gathering photos show members, including a child. Curators are named publicly.

**Options considered:** Manual checking before each release.

**Decision:** consent_named on curators and photo_consent on gatherings/photos. The build refuses to publish a name or photo without consent and falls back to a café-only image.

**Consequences:** More data entry, but a missed consent can never slip through.
