# Store settings as YAML, a generated description and a drift check
<!-- index | refs: #35, PR #36 | area: Docs, release -->

**Date:** 2026-11-28 · **Area:** Docs, release · **Issue:** [#35](https://github.com/vectorviolet/the-hunted/issues/35) · **PR:** [#36](https://github.com/vectorviolet/the-hunted/pull/36)

## Context

itch.io has no API for editing a game page, so the page is pasted by hand and the facts behind it
lived in prose in `docs/store/README.md`. The decision, the options (keep prose, YAML with a
generator and a drift check, browser automation) and why automation was rejected are in
[Highrise's entry](https://github.com/vectorviolet/highrise/blob/main/docs/devlog/2026-11-28-store-settings-as-yaml.md)
and its [ADR 0005](https://github.com/vectorviolet/highrise/blob/main/docs/decisions/0005-store-settings-as-data.md).
The Hunted copies that model: `scripts/gen_store.py`, `scripts/check_store_drift.py`, the weekly
`store-drift.yml` workflow and their tests.

## What is different here

- No `config/lang/` in this game, so the generator doesn't cross-check the languages (one,
  English). No banner on the page.
- The README called the tagline, tags and cover "proposals until the owner picks". The live page
  already has them, so `store.yaml` records what the page has (tagline unchanged; tags include
  Local Co-Op, Local multiplayer and AI Assisted; the cover is `candidates/a-menu-scene.png`; the
  theme font is 04b_03) and the proposal wording is gone.
- The macOS first-launch text said "right-click it and choose Open", which stopped working in
  macOS 15. It now says System Settings > Privacy & Security > Open Anyway, in the description and
  the install instructions.
- The author link is LinkedIn.

## Result

The first drift run against the live page lists exactly two differences until the owner pastes the
new description: the macOS wording and the repository links (the page still links
`vectorviolet/hunted`, the repository's old name; GitHub redirects it).
