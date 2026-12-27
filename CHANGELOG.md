# Changelog

All notable changes to this project are documented here.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project aims to
follow [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- Session logs: the desktop builds write one log file per session (with the traceback after a crash), show a message box when the game crashes and a notice on the next start. A new SETTINGS button in the main menu's bottom-left corner opens a page with LOGS, which opens the logs folder; the browser build logs to its console and has no such button ([#57](https://github.com/vectorviolet/the-hunted/issues/57), [devlog](docs/devlog/2026-12-27-session-logs.md)).

### Changed

- Updated pygamine to 2.1.0, which adds the session logs.

## [0.4.0] – 2026-12-10

### Added

- The menus show the game's version in the bottom-right corner (`v0.3.0` in a release, `v0.3.0-dev` from source): on the main menu, mode menu, credits, "Thanks for playing" popup and level select, never during the countdown or a round. It is Silkscreen in the palette's bone color on a dark plate, readable on every menu backdrop; the builds bundle `pyproject.toml` as the version's source ([devlog](docs/devlog/2026-11-29-version-label.md)).

- Debug mode: F2 outlines the game's own screens, which the engine can't find because the UI is drawn by hand: menu buttons and panels, level cards, the ground, platforms, shots and both players (sprite box in green, the hitbox the combat uses in cyan). The object under the mouse is thicker and yellow, with its name, position and size. F1 adds the screen, the menu page or level, and the platform and bullet counts to its panel. Nothing runs while the keys are off ([#49](https://github.com/vectorviolet/the-hunted/issues/49), [devlog](docs/devlog/2026-12-10-debug-borders.md)).

### Changed

- The mouse cursor is the operating system's (pygamine's hardware cursor) instead of a sprite drawn on the canvas, so it no longer lags a frame behind the mouse. Same three cursors (arrow, hand over buttons, grab while pressing), same size at every window size, same hotspots; in the browser it stays a drawn cursor. `src/cursor.py` is gone ([devlog](docs/devlog/2026-11-30-hardware-cursor.md)).
- Updated pygamine: the F11 fullscreen toggle in the browser and the browser helpers now come from the engine (Hunted's own `src/util/web.py` and `cycle_window_mode` are gone). F11 shows a small "Fullscreen" / "Windowed" label at the bottom center, on desktop too, in a dark pill in the game's pixel font and palette (the engine anti-aliases the pill's text). The engine's private-window notice is off: the game has no saves.
- Updated pygamine to 1.1.0: the engine holds the frame cap exactly (the game's 60 FPS runs at 60.0, not about 60.3), F2 shows debug borders and F1 a larger panel.
- Updated pygamine to 2.0.0: nothing changes in the game itself; the engine fixes window handling (a saved window larger than the screen is ignored, the window is centered when leaving fullscreen).

### Development

- A "Web smoke" workflow starts the browser bundle in headless Chrome on pushes to `main` and on demand (not a required check, not on pull requests); `uv run python -m pygamine.devtools.web_smoke` does the same locally.
- The icon candidates moved from `scripts/icons/` to `art/icon/` (new `art/README.md`), so `scripts/` holds code only; `scripts/make_icon.py` reads them from there ([#47](https://github.com/vectorviolet/the-hunted/issues/47)).
- Adopted pygamine's shared tooling ([#42](https://github.com/vectorviolet/the-hunted/issues/42)): the browser build, the store generator and drift check (`scripts/gen_store.py` is now only this game's config), the devlog index generator and the codespell word list now come from the engine, so their local copies are gone. The browser loader no longer draws Chrome's white focus frame around the game, and the web bundle ships PyYAML's license. The notice pill and the version label render hard-edged text through the engine's own options, the credits wrap with the engine's `wrap_text`, and the window icon is set through `Application(window_icon=...)`.
- The itch.io page's settings live in `docs/store/store.yaml`; `scripts/gen_store.py` renders the description and a field-by-field checklist from it and checks it against the repo (the tests run `--check`), and a weekly workflow compares the public page with it and keeps one issue open while they differ. The macOS first-launch text now points to System Settings > Privacy & Security > Open Anyway, and the author link is LinkedIn ([devlog](docs/devlog/2026-11-28-store-settings-as-yaml.md)).
- Docs: the itch.io description ends with a Support section linking to Buy Me a Coffee ([#51](https://github.com/vectorviolet/the-hunted/pull/51)).

## [0.3.0] – 2026-11-21

### Added

- An art style guide (`docs/design/art-style.md`) and the scripts that generate and clean up the art (`scripts/art_gen/`, optional `art` dependency group).
- CREDITS.md (its asset table is generated from `assets/SOURCES.yaml` and lists the assets still waiting for a source or replacement), the asset packs' license texts in `licenses/assets/` (shipped with every build), CONTRIBUTING.md, SECURITY.md, an architecture guide and the devlog and decisions indexes. No change to how the game plays.
- CI runs ruff (lint and format), codespell (American English) and mypy next to the tests. No change to how the game plays.
- Hunted in the browser: the release workflow builds an HTML5 bundle with pygbag, pushes it to the itch.io `html5` channel and attaches `hunted-web.zip` to the GitHub release once the desktop release succeeded; F11 toggles fullscreen and the browser skips the splash screen ([ADR 0001](docs/decisions/0001-web-build.md), [devlog](docs/devlog/2026-11-20-browser-build-and-installer.md)).
- A Windows installer, `hunted-windows-setup.exe` (English or Turkish setup, you pick the folder; Start Menu shortcut, optional desktop shortcut), next to the zips on the GitHub release. The game has an app icon (a vampire face, AI-generated; the owner picked candidate A): the window, the Windows exe, the installer and the browser tab show it.

### Changed

- The repository is now `vectorviolet/the-hunted` (it was `vectorviolet/hunted`): every link, badge and script that named the old URL points at the new one. The game, the build file names (`hunted-windows.zip`, `hunted.exe`, ...) and the itch.io page are unchanged. The README title is a pixel-art wordmark in the title font (`docs/logo.png`, made by `scripts/make_logo.py`) above a row of CI, release, license, coverage and Python badges ([devlog](docs/devlog/2026-11-21-readme-logo.md)). No change to how the game plays.
- README and itch.io store material refreshed: the README shows the new menu flow (PLAY > VS AI / PVP, CREDITS, EXIT), links the browser build and the installer and has new screenshots; `docs/store/` has the edit-page checklist, the page description, three cover candidates (630x500) and a GitHub social preview. `scripts/art_gen/` retakes all the media. No change to how the game plays.
- The main menu is now pages with back buttons: PLAY, CREDITS and EXIT, then a mode menu (VS AI, PVP, BACK) before the countdown and level select, instead of one screen with START and the 1 PLAYER / 2 PLAYER toggles. The credits page is built from `assets/SOURCES.yaml` (by `scripts/gen_credits.py`, into `src/credits_data.py`) and scrolls (mouse wheel or arrow keys). The mode menu, credits and level select have a BACK button, and Esc does the same one page up. EXIT quits on desktop; in the browser build, EXIT and Esc on the main menu open a "Thanks for playing" popup with a link to the itch.io page instead (this fixes Esc freezing the browser page). ([devlog](docs/devlog/2026-11-20-main-menu-pages.md)).
- One consistent pixel-art style for everything (AI-generated with OpenAI Codex, cleaned up to one shared palette): a night background for each level and the menu (the old mountain parallax is gone), new platform and ground art per level, iron menu buttons, panel and level-select card frames, a new cursor, a countdown of pixel glyphs (3, 2, 1, GO, each 15 frames; it replaces the ring and its 0) and a HUD in the palette. The text uses the pixel fonts Jacquard 12 (titles) and Silkscreen (SIL OFL) instead of Comic Neue. The browser loader page uses the same palette. The peasant's bullets are gold with a dark outline so they show on the dark backgrounds. The README screenshots, the preview and the store covers are retaken (the old cover had a third-party character). No change to how the game plays.
- The game is 16:9 now: it draws on a 960x540 canvas (it was 800x600) that pygamine scales with nearest-neighbor, so fullscreen on a 1920x1080 screen is an exact 2x. The backgrounds are 16:9, the platform layouts are stretched to the full width (same vertical steps, so the same jumps), and the menu, level select, countdown and browser page follow. The README screenshots and preview.gif are 1920x1080 frames of it.
- The vampire and the peasant have new pixel-art sprites (AI-generated with OpenAI Codex, then cleaned up with a script) in one shared style. Same 64x64 frames, names and counts, so the animation and hitboxes are unchanged. The old vampire (no known source) and the peasant by Redshrike (CC BY 3.0) are gone, and the unused `peasant/standing.png` was removed.
- The menu music, chase music and jump sound are replaced with CC0 audio (Ogg Vorbis): the two
  CC BY-SA 4.0 tracks by wyver9 and the jump sound of unknown origin are gone. Same places in the game.
- Code style: return types on every function, a few types tightened, and the code reformatted with ruff. No behavior change.
- pygamine updated to 1.0.0+14 (`0049da0`, the commit Chokepoint and Highrise use). No API changes affected Hunted; the game looks and plays the same.
- The unlicensed remove.bg countdown frames (49 PNGs) are gone from the repo; the countdown is now
  drawn from the new glyph art (see the art style entry above).

### Fixed

- Space no longer fires for Player 1 in PVP: the arrow keys player fires with Right Ctrl only, and Space belongs to Player 2 (VS AI still accepts both).

## [0.2.1] – 2026-10-24

### Added

- Tests for the modules that had no coverage.

### Changed

- Text uses the bundled Comic Neue (SIL OFL) instead of the system Comic Sans, so the game looks the
  same on every machine; sizes are scaled to keep the layout.
- Startup now opens with the shared splash all the sibling games use: the publisher clip, then
  the pygame logo.
- pygamine updated to 0.19.0, now at `vectorviolet/pygamine`; repo links point at `vectorviolet`.
- The smoke test now runs the game's real `run()`, splash included, instead of stepping frames by hand.

## [0.2.0] – 2026-08-12

### Added

- Startup splash screen.
- CI workflow running `pygamine`'s test suite, a real app-level test suite covering physics, combat
  and AI, and an app-level smoke test that boots `Game()` and cycles every state.
- itch.io/storefront cover art.

### Changed

- Replaced unlicensed music with CC BY-SA 4.0 tracks by wyver9, and unlicensed background/platform
  art with CC0 parallax background and tiled ground.
- Renamed the `pygame_core` submodule/dependency to `pygamine`.
- Converged `pygame_core` with sibling projects; letterboxing now lives in Hunted itself.

### Fixed

- Editable `pygame-core` install not actually taking effect.
- Stale sibling-project references in `CLAUDE.md`.

## [0.1.0] – 2026-07-07

Initial release. Renamed from an earlier prototype ("start") to The Hunted, migrated onto
`pygame_core` with a single-player AI opponent mode, PyInstaller build/release automation, and
itch.io publishing.
