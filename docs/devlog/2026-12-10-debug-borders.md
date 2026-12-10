# Debug borders on F2
<!-- index | refs: #49, PR #54 -->

**Date:** 2026-12-10 · **Area:** Tooling · **Issue:** [#49](https://github.com/vectorviolet/the-hunted/issues/49)

## Context

pygamine 1.1.0 added F2 (borders) next to F1 (the panel), with the owner's rule that every game
looks the same in debug mode: green outlines, and the object under the mouse thicker and yellow
with its name, position and size ([ADR 0014](../../src/pygamine/docs/decisions/0014-debug-borders-and-panel.md)).
The engine finds the objects of a `PanelManager` by itself. The Hunted draws everything by hand,
so F2 showed nothing here until the game used the engine's `draw_debug_borders()` hook.

## Decision

`src/debug_borders.py` builds a list of named rects for the current screen, and `Game` draws it from
`draw_debug_borders()`. The hook is only called while F2 is on, so nothing is collected or drawn
while it is off. Every rect is one the game already uses, not a copy of the layout:

- Menu: `Menu.button_rects()`, the panel rects (`PANELS`) and the credits' scroll view, only while
  the page is shown (the countdown hides the buttons, so they lose their outline too).
- Level select: `GameRenderer.level_card_rect(i)` and `back_rect()`, the rects a click is tested
  against. A hovered card is *drawn* 6 px higher; the outline stays on the click area.
- Round: the ground and platforms (`Platform.rect`, new), the shots (`Projectile.rect`, the one the
  combat tests) and both players: the sprite (`Player.rect`, new) in green and `Player.hitbox`, the
  box the combat tests, in cyan.

Colors: green is where something is drawn, cyan is what collides, yellow is the hovered box (the
topmost one, so a player's hitbox wins over its sprite where they overlap). The HUD plates and
health bars are not outlined: they are drawn from the same few numbers as the sprites and don't
click or collide.

F1 gets lines from `debug_lines()` (the engine calls it only while F1 is on): the screen, then the
menu page and its button count, the number of level cards, or the level with its platform and bullet counts, then the name of the hovered box. The engine's own "Under mouse" line stays `-` here: it reads a `PanelManager`, which this game doesn't have.

![The mode menu with F2 on, the PVP button hovered](img/49-menu-f2.png)

![The level select with F2 on, the second card hovered](img/49-select-f2.png)

![A round with F1 and F2 on, a player's hitbox hovered](img/49-game-f1-f2.png)

## Options and rejected alternatives

- **Copy Chokepoint's `debug_borders.py`.** It converts world rects through a camera and draws
  turret ranges and click paddings. This game has no camera (everything is on the 960x540 canvas)
  and few shapes, so only its look (colors, hover label) was kept, not its structure.
- **Give the game a `PanelManager`** so the engine outlines the buttons by itself. That would
  mean moving the hand-built UI to YAML panels, far beyond this issue; the game's rects are
  already public (`button_rects()`, `level_card_rect()`).
- **Also outline the HUD plates, health bars and role tags.** Rejected: they are drawn from the
  same numbers as the sprites and neither click nor collide, so their boxes would only add noise.

## Result

`tests/test_debug_borders.py` checks that each rect is the game's own, the hover label and
thickness, that nothing is collected or drawn with both keys off (and that F2 alone doesn't build the
panel's lines), and that F1, F2 and both run on the menu, level select and round.
