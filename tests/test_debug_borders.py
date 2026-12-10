"""F2 borders and F1 lines: every rect comes from the game's own objects, nothing runs while
the keys are off, and F1 and F2 work alone and together on every screen."""

import pygame
import pytest
from pygamine import Debug

import settings
from debug_borders import (
    HITBOX_COLOR,
    HOVER_COLOR,
    SPRITE_COLOR,
    Box,
    box_at,
    draw_boxes,
    game_boxes,
    level_select_boxes,
    menu_boxes,
)
from entities import Platform, Projectile
from game import Game
from menu import BUTTONS, CREDITS_VIEW, IDLE, PAGE_CREDITS, PAGE_MAIN, PAGE_MODE, PANELS

SCREENS = ("menu", "level_select", "game")


@pytest.fixture(scope="module")
def game():
    return Game()


@pytest.fixture(autouse=True)
def clean_game(game):
    """Every test starts with both keys off and the players reset, and leaves nothing
    behind whether or not its asserts pass."""

    def reset():
        game._show_debug_borders = False
        game._is_in_debug_mode = False
        game._countdown = IDLE
        game._world.bullets.clear()
        game._reset_players()
        game.mouse.position = (0, 0)

    reset()
    yield
    reset()


def show(game_, screen):
    """Puts the game on `screen` (the menu on its main page)."""
    game_._menu.go_to(PAGE_MAIN)
    if screen == "game":
        game_._reset_players()
        game_._current_level = 0
        game_._enter_game()
    else:
        game_._state = Game.STATE_MENU if screen == "menu" else Game.STATE_LEVEL_SELECT


def outline_pixels(surface, rect, color):
    """The pixels of `rect`'s top edge that are `color`."""
    return [
        surface.get_at((x, rect.top))[:3] == color for x in range(rect.left, rect.right)
    ]


def test_menu_buttons_use_the_menus_own_rects(game):
    game._menu.go_to(PAGE_MODE)
    boxes = menu_boxes(game._menu, True, game._p1, None)

    buttons = {b.name: b.rect for b in boxes if b.name.startswith("button ")}
    assert buttons == {
        f"button {name}": rect for name, rect in game._menu.button_rects().items()
    }
    assert buttons["button pvp"] is BUTTONS[PAGE_MODE]["pvp"][1]


def test_the_credits_page_outlines_its_panel_and_scroll_view(game):
    game._menu.go_to(PAGE_CREDITS)

    boxes = menu_boxes(game._menu, True, game._p1, None)

    rects = {b.name: b.rect for b in boxes}
    assert rects["credits panel"] == PANELS[PAGE_CREDITS]
    assert rects["credits view"] == CREDITS_VIEW


def test_no_buttons_are_outlined_while_the_countdown_runs(game):
    game._menu.go_to(PAGE_MODE)

    boxes = menu_boxes(game._menu, False, game._p1, game._p2)

    assert [b.name for b in boxes if b.name.startswith("button")] == []
    assert any(b.name.endswith("hitbox") for b in boxes)  # the players are still there


def test_level_select_outlines_each_card_and_back(game):
    boxes = level_select_boxes(game._renderer, len(settings.LEVELS))

    assert [b.rect for b in boxes[:-1]] == [
        game._renderer.level_card_rect(i) for i in range(len(settings.LEVELS))
    ]
    assert boxes[-1] == Box("button back", game._renderer.back_rect(), SPRITE_COLOR)


def test_a_player_has_a_sprite_box_and_the_hitbox_the_combat_uses(game):
    show(game, "game")
    vampire = game._vampire

    boxes = {
        b.name: b
        for b in game_boxes(
            game._world, game._renderer.ground("classic"), game._p1, game._p2
        )
    }

    role = "P1" if vampire is game._p1 else "P2"
    assert boxes[f"{role} vampire"] == Box(
        f"{role} vampire", vampire.rect, SPRITE_COLOR
    )
    assert boxes[f"{role} vampire hitbox"].rect is vampire.hitbox
    assert boxes[f"{role} vampire hitbox"].color == HITBOX_COLOR


def test_the_round_outlines_ground_platforms_and_bullets(game):
    show(game, "game")
    game._world.bullets.append(Projectile(100, 200, 4, (255, 0, 0), 1))

    boxes = game_boxes(
        game._world, game._renderer.ground("classic"), game._p1, game._p2
    )

    by_name = {b.name: b.rect for b in boxes}
    assert by_name["ground"] == pygame.Rect(
        0, settings.GROUND_Y, 960, 540 - settings.GROUND_Y
    )
    for i, plat in enumerate(game._world.platforms):
        assert by_name[f"platform {i + 1}"] == pygame.Rect(
            plat.x, plat.y, plat.width, plat.height
        )
    assert by_name["bullet 1"] == game._world.bullets[0].rect


def test_the_topmost_box_under_the_mouse_is_hovered():
    under = Box("under", pygame.Rect(0, 0, 50, 50), SPRITE_COLOR)
    over = Box("over", pygame.Rect(10, 10, 10, 10), HITBOX_COLOR)

    assert box_at([under, over], (12, 12)) is over
    assert box_at([under, over], (40, 40)) is under
    assert box_at([under, over], (90, 90)) is None


def test_draw_boxes_outlines_and_highlights_the_hovered_one():
    surface = pygame.Surface((200, 200))
    a = Box("a", pygame.Rect(20, 60, 40, 40), SPRITE_COLOR)
    b = Box("b", pygame.Rect(100, 60, 40, 40), HITBOX_COLOR)

    draw_boxes(surface, [a, b], (110, 70))

    assert all(outline_pixels(surface, a.rect, SPRITE_COLOR))
    assert all(outline_pixels(surface, b.rect, HOVER_COLOR))  # thicker, yellow
    assert surface.get_at((b.rect.left + 1, b.rect.top + 1))[:3] == HOVER_COLOR
    # The label (name, position, size) sits above the hovered box, in its color.
    label = Debug._label_surface("b (100, 60) 40x40", HOVER_COLOR)
    above = pygame.Rect(0, 0, *label.get_size())
    above.bottomleft = b.rect.topleft
    drawn = surface.subsurface(above).copy()
    expected = pygame.Surface(above.size)
    expected.blit(label, (0, 0))
    assert pygame.image.tobytes(drawn, "RGB") == pygame.image.tobytes(expected, "RGB")


@pytest.mark.parametrize("screen", SCREENS)
def test_f2_outlines_the_screens_own_rects(game, screen):
    show(game, screen)
    game._show_debug_borders = True
    plain = pygame.Surface(game.window.get_size())
    game.draw()
    plain.blit(game.window, (0, 0))

    game.draw()
    game.draw_debug_borders()

    boxes = game._debug_boxes()
    assert boxes
    assert pygame.image.tobytes(game.window, "RGB") != pygame.image.tobytes(
        plain, "RGB"
    )


@pytest.mark.parametrize("screen", SCREENS)
@pytest.mark.parametrize(
    ("f1", "f2"),
    [(True, False), (False, True), (True, True)],
    ids=["F1", "F2", "F1+F2"],
)
def test_f1_and_f2_work_alone_and_together_on_every_screen(game, screen, f1, f2):
    show(game, screen)
    game._debug_panel = None
    game._is_in_debug_mode = f1
    game._show_debug_borders = f2

    game._frame()

    assert (game._debug_panel is not None) == f1


def test_nothing_is_collected_or_drawn_while_both_keys_are_off(game, monkeypatch):
    calls = []
    monkeypatch.setattr(game, "_debug_boxes", lambda: calls.append("boxes") or [])
    monkeypatch.setattr(game, "debug_lines", lambda: calls.append("lines") or [])
    monkeypatch.setattr(Debug, "draw_rect", lambda *a, **k: calls.append("rect"))
    for screen in SCREENS:
        show(game, screen)
        game._frame()

    assert calls == []


def test_f2_alone_does_not_ask_for_the_panels_lines(game, monkeypatch):
    calls = []
    monkeypatch.setattr(game, "debug_lines", lambda: calls.append("lines") or [])
    show(game, "menu")
    game._show_debug_borders = True

    game._frame()

    assert calls == []


@pytest.mark.parametrize(
    ("screen", "expected"),
    [
        ("menu", ["Screen: menu", "Page: main, buttons: 3"]),
        (
            "level_select",
            ["Screen: level_select", f"Level cards: {len(settings.LEVELS)}"],
        ),
        (
            "game",
            [
                "Screen: game",
                f"Level: 1, platforms: {len(settings.LEVELS[0]['platforms'])}, bullets: 0",
            ],
        ),
    ],
)
def test_f1_lines_count_what_the_screen_holds(game, screen, expected):
    show(game, screen)

    assert game.debug_lines()[:-1] == expected  # the last line is the hovered box


def test_f1_counts_follow_the_bullets_in_the_air(game):
    show(game, "game")
    game._world.bullets.append(Projectile(100, 200, 4, (255, 0, 0), 1))

    assert game.debug_lines()[1].endswith("bullets: 1")


def test_platform_rect_is_where_it_is_drawn():
    plat = Platform((30, 200), 160, 24)

    assert plat.rect == pygame.Rect(30, 200, 160, 24)


def test_player_rect_is_the_sprite_blit_area(game):
    player = game._p1
    player.x, player.y = 123.7, 45.2

    assert player.rect == pygame.Rect(123, 45, player.width, player.height)


def test_a_button_over_a_player_is_hovered_not_the_player(game):
    game._menu.go_to(PAGE_MAIN)
    button = game._menu.button_rects()["play"]
    game._p1.x, game._p1.y = button.centerx - 32, button.centery - 32
    game._p1._update_hitbox()
    boxes = menu_boxes(game._menu, True, game._p1, None)

    assert any(
        b.rect.collidepoint(button.center) for b in boxes[:2]
    )  # the player is there
    assert box_at(boxes, button.center).name == "button play"


def test_f1_names_the_hovered_box(game):
    show(game, "menu")
    play = game._menu.button_rects()["play"]

    game.mouse.position = play.center
    assert game.debug_lines()[-1] == "Hovered box: button play"
    game.mouse.position = (0, 0)
    assert game.debug_lines()[-1] == "Hovered box: -"
