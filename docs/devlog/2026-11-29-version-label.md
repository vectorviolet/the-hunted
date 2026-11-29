# The version in the menus
<!-- index | refs: #38 -->

**Date:** 2026-11-29 · **Area:** UI · **Issue:** [#38](https://github.com/vectorviolet/the-hunted/issues/38)

## Context

Every VectorViolet game shows its version in the corner of its menus, so a bug report or a
screenshot says which build it came from. pygamine added the label to the engine
(`Application.version_label`, [ADR 0007](../../src/pygamine/docs/decisions/0007-version-label.md),
owner decisions in pygamine #68): menus only, `v0.3.0` in a release, `v0.3.0-dev` from source, games
opt in. The Hunted has no settings page, so the label is simply always on. The same PR bumps
pygamine to the commit that has it (and the shared F11 label, the bottom-center notice and the
browser helpers), so Hunted's own `src/util/web.py` and `cycle_window_mode` are gone.

Where it shows: the main menu, mode menu, credits, the "Thanks for playing" popup and the level
select. It is not drawn during the countdown that starts a round, nor during the round.

## Options

The label sits over the menu's stone ground, which is uneven (dark mortar, bright brick edges), so
the first question was whether any one text color is readable there. Before, then the options
(bottom-right corner, 2x zoom; top left is the menu without a label):

![The corner without a label, with the engine default, white without a plate and white on a plate](img/38-label-options.png)

1. **Engine default** (light gray, opacity 110, pygame's default font; top right). Nearly
   invisible on the bricks. The owner found the same default unreadable in Highrise.
2. **White, opacity 255, Silkscreen 16, no plate** (bottom left). Better, but the brightest
   background pixel under the label, `(154, 139, 138)`, gives only 3.26:1 against white, below the
   WCAG AA 4.5:1 for normal text. No other single color fixes it either: most of the area behind
   the label is dark and a few pixels are light.
3. **White on a dark plate** (bottom right). A rounded INK `(20, 14, 20)` plate, 8 by 4 px larger
   than the text, behind white Silkscreen 16 at full opacity: about 19:1 on every menu screen.

## Decision

Option 3, decided by the owner. The plate is drawn by the game (`Game._draw_version_label`), not
the engine, because the engine label has no backdrop. The font is the game's own Silkscreen at 16
(a multiple of its 8 px grid; the label is drawn on the 960x540 canvas, so the existing
nearest-neighbor scaling keeps it sharp). Silkscreen has capitals only, so `v0.3.0-dev` reads
`V0.3.0-DEV`. The engine renders the text anti-aliased, which adds a few blended edge pixels.

`tests/test_version_label.py` renders the real menus and checks every pixel under the label against
WCAG 4.5:1, that the label never overlaps a button or card, and that it is not drawn during the
countdown or a round.

![The main menu with the label](img/38-menu-after.png)

## Rejected

- **A semi-transparent or colored text without a plate:** cannot reach 4.5:1 on this ground (above).
- **Moving the label:** the corner is where the other games have it, and the ground spans the whole
  bottom edge anyway.
- **A generated version file:** see ADR 0007; the builds bundle `pyproject.toml` instead
  (`hunted.spec`, `scripts/build_web.py`).

## Result

Menus show a readable version in the bottom-right corner. The smoke test draws a menu with the label
on and checks the text starts with "v", so a build that forgot `pyproject.toml` fails loudly. A local
PyInstaller build has `pyproject.toml` in `_internal/`; the web stage has it next to `main.py`
(`tests/test_build_web.py`).
