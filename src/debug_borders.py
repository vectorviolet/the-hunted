"""F2 borders for the game's hand-drawn screens, and the numbers for F1.

The game has no `PanelManager`, so pygamine outlines nothing here by itself. Every rect below
is the one the game already clicks, collides or draws with (`Menu.button_rects()`,
`GameRenderer.level_card_rect()`, `Player.hitbox`, ...): this module only collects them, so
a layout change shows up in the borders without a second copy to update.

Colors (the legend is in docs/devlog/2026-12-10-debug-borders.md):

    green    where a thing is drawn: a button, a card, a panel, a player's sprite, a platform
    cyan     what collides: a player's hitbox, a shot
    yellow   the object under the mouse (the topmost box), thicker, with its name,
             position and size, like the engine's own UI outlines

Nothing here runs while F2 (borders) and F1 (the panel) are off: `Game` calls these functions
from `draw_debug_borders()` and `debug_lines()`, which the engine calls only while the key is on.
"""

from __future__ import annotations

from collections.abc import Sequence
from typing import NamedTuple

import pygame
from pygamine import Debug

import settings
from entities import Platform, Player
from menu import CREDITS_VIEW, PAGE_CREDITS, PANELS, Menu
from renderer import GameRenderer
from world import GameWorld

SPRITE_COLOR = Debug.GIZMO_COLOR
HITBOX_COLOR = settings.DEBUG_HITBOX
HOVER_COLOR = Debug.HOVER_COLOR


class Box(NamedTuple):
    """One outlined rect: its name (for the hover label), the rect and the outline color."""

    name: str
    rect: pygame.Rect
    color: tuple[int, int, int]


def player_boxes(label: str, player: Player) -> list[Box]:
    """A player's sprite and the hitbox the combat uses, named for its role."""
    name = f"{label} {'vampire' if player.vampire else 'peasant'}"
    return [
        Box(name, player.rect, SPRITE_COLOR),
        Box(f"{name} hitbox", player.hitbox, HITBOX_COLOR),
    ]


def menu_boxes(
    menu: Menu, countdown_idle: bool, p1: Player, p2: Player | None
) -> list[Box]:
    """The menu page: panel, buttons and the players. While a countdown runs the page's
    buttons and panel are not drawn (nor clickable), so they have no outline either."""
    # Last is topmost for `box_at`, so the order is Menu.draw()'s: players, then the page.
    boxes = player_boxes("P1", p1)
    if p2 is not None:
        boxes += player_boxes("P2", p2)
    if countdown_idle:
        if menu.page in PANELS:
            boxes.append(Box(f"{menu.page} panel", PANELS[menu.page], SPRITE_COLOR))
        if menu.page == PAGE_CREDITS:
            boxes.append(Box("credits view", CREDITS_VIEW, SPRITE_COLOR))
        boxes += [
            Box(f"button {name}", rect, SPRITE_COLOR)
            for name, rect in menu.button_rects().items()
        ]
    return boxes


def level_select_boxes(renderer: GameRenderer, level_count: int) -> list[Box]:
    """The level cards and BACK, at the rects a click is tested against."""
    boxes = [
        Box(f"card {i + 1}", renderer.level_card_rect(i), SPRITE_COLOR)
        for i in range(level_count)
    ]
    boxes.append(Box("button back", renderer.back_rect(), SPRITE_COLOR))
    return boxes


def game_boxes(world: GameWorld, ground: Platform, p1: Player, p2: Player) -> list[Box]:
    """A round: the ground, the platforms, the shots and both players."""
    boxes = [Box("ground", ground.rect, SPRITE_COLOR)]
    boxes += [
        Box(f"platform {i + 1}", plat.rect, SPRITE_COLOR)
        for i, plat in enumerate(world.platforms)
    ]
    boxes += [
        Box(f"bullet {i + 1}", bullet.rect, HITBOX_COLOR)
        for i, bullet in enumerate(world.bullets)
    ]
    boxes += player_boxes("P1", p1) + player_boxes("P2", p2)
    return boxes


def box_at(boxes: Sequence[Box], position: tuple[float, float]) -> Box | None:
    """The topmost (last drawn) box under `position`, if any."""
    for box in reversed(boxes):
        if box.rect.collidepoint(position):
            return box
    return None


def draw_boxes(
    surface: pygame.Surface, boxes: Sequence[Box], position: tuple[float, float]
) -> None:
    """Outlines `boxes`; the one under `position` is thicker and labeled with its name,
    position and size, like the engine's own outlines."""
    hovered = box_at(boxes, position)
    for box in boxes:
        if box is not hovered:
            Debug.draw_rect(surface, box.rect, box.color)
    if hovered is not None:
        r = hovered.rect
        label = f"{hovered.name} ({r.x}, {r.y}) {r.width}x{r.height}"
        Debug.draw_rect(surface, r, HOVER_COLOR, label, 2)
