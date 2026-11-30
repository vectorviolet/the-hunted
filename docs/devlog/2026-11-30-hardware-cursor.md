# The hardware cursor
<!-- index | refs: #44, PR #45 -->

**Date:** 2026-11-30 · **Area:** UI · **Issue:** [#44](https://github.com/vectorviolet/the-hunted/issues/44)

## Context

The Hunted drew its own cursor (`src/cursor.py`) as a sprite on the 960x540 canvas every frame, so
it lagged a frame behind the real mouse and froze when the game stalled. pygamine added a hardware
cursor with named states (`Mouse.set_cursors`, [ADR 0011](../../src/pygamine/docs/decisions/0011-hardware-cursor-states.md),
pygamine #87): the operating system draws it. The same PR bumps pygamine to the commit that has it.

## Options

The art is pixel art, drawn at the canvas size, so the cursor has to be scaled to the window like
everything else. pygamine can scale it by the window's exact factor (default) or round the factor to
a whole number (`integer_scale=True`). Today's cursor is 18x28 canvas pixels, so it shows as
24x37 px in a 1280-wide window, 36x56 at 1920 and 72x112 at 3840 (measured with
`pygame.mouse.get_cursor()` in a real window; the arrow is shown):

![Fractional and integer scaling of the three cursors at 1280, 1920 and 3840 wide](img/44-cursor-scale-options.png)

1. **Fractional (default).** The same size as today at every window size. At 1920 and 3840 (exact
   2x and 4x) it is crisp; at 1280 (1.33x) some pixels are wider than others, exactly like the rest
   of the canvas, which is scaled nearest-neighbor too.
2. **Integer.** Uniform pixels, but at 1280 it rounds 1.33x down to 1x, a 25% smaller cursor than today
   (18x28), and it steps in size as the window is resized.

## Decision

Fractional (the default), because the issue asks for the same cursors and today's size, and it is as
crisp as the canvas itself. Hotspots are the issue's: arrow (0, 0), hand (8, 0), grab (12, 14); they sit on
the arrow's tip, on the hand's fingertip (top row, x 6 to 9) and in the middle of the closed hand
(the center of its 24x28 image). On the web the engine's default applies (a software cursor).

Rejected: keeping the sprite cursor (the lag the issue is about), and `integer_scale=True` (smaller
at 1280).

## Result

`src/cursor.py` is gone; the states and hotspots are `settings.CURSORS`, registered once in
`Game.__init__`, and `Game` and `Menu` switch states in the same places as before. A hardware cursor
is not part of a captured frame, so the screenshot scripts look as before.
