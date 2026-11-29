"""The version label in the menus' bottom-right corner (#38): where it shows, that it is
readable on the real menu backdrops and that it never covers a button."""

import pygame
import pytest

import settings
from game import Game
from menu import BUTTONS, IDLE, PAGE_CREDITS, PAGE_MAIN, PAGE_MODE, PAGE_THANKS

MIN_CONTRAST = 4.5  # WCAG AA for normal text
MENU_PAGES = (PAGE_MAIN, PAGE_MODE, PAGE_CREDITS, PAGE_THANKS)


@pytest.fixture(scope="module")
def game():
    return Game()


@pytest.fixture
def draws(game, monkeypatch):
    """Counts the label's draw() calls instead of drawing the text, so a test can read
    what is under it."""
    calls = []
    monkeypatch.setattr(game.version_label, "draw", lambda surface: calls.append(1))
    return calls


def _show(game, state, page=PAGE_MAIN, two_players=False, countdown=IDLE):
    game._world.two_players = two_players
    game._state = state
    game._countdown = countdown
    game._menu.go_to(page)
    game.update()
    game.draw()


def _channel(value: int) -> float:
    v = value / 255
    return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4


def _luminance(color) -> float:
    r, g, b = color[:3]
    return 0.2126 * _channel(r) + 0.7152 * _channel(g) + 0.0722 * _channel(b)


def contrast(a, b) -> float:
    """WCAG contrast ratio of two colors."""
    high, low = sorted((_luminance(a), _luminance(b)), reverse=True)
    return (high + 0.05) / (low + 0.05)


def _text_color() -> tuple[int, int, int]:
    """The label's color as it lands on screen (the style is fully opaque)."""
    assert settings.VERSION_LABEL_OPACITY == 255
    return settings.VERSION_LABEL_COLOR


def _every_menu_screen():
    for page in MENU_PAGES:
        for two_players in (False, True):
            yield Game.STATE_MENU, page, two_players
    yield Game.STATE_LEVEL_SELECT, PAGE_MAIN, False


@pytest.mark.parametrize("state, page, two_players", list(_every_menu_screen()))
def test_the_text_is_readable_on_every_menu_screen(
    game, draws, state, page, two_players
):
    _show(game, state, page, two_players)
    rect = game.version_label.rect(game.window)
    assert draws == [1]

    worst = min(
        contrast(_text_color(), game.window.get_at((x, y)))
        for x in range(rect.left, rect.right)
        for y in range(rect.top, rect.bottom)
    )

    assert worst >= MIN_CONTRAST


def test_the_label_shows_the_version_and_stays_on_the_canvas(game):
    _show(game, Game.STATE_MENU)
    rect = game.version_label.rect(game.window)

    assert game.version_label.text.startswith("v")
    assert game.window.get_rect().contains(rect)
    # Real glyphs landed in the corner, in the label's own color.
    pixels = {
        tuple(game.window.get_at((x, y)))[:3]
        for x in range(rect.left, rect.right)
        for y in range(rect.top, rect.bottom)
    }
    assert _text_color() in pixels


@pytest.mark.parametrize("countdown", [0, 30])
def test_it_is_not_drawn_while_the_countdown_runs(game, draws, countdown):
    _show(game, Game.STATE_MENU, countdown=countdown)
    assert draws == []


def test_it_is_not_drawn_during_a_round(game, draws):
    game._world.two_players = False
    game._enter_game()
    game.update()
    game.draw()
    assert game._state == Game.STATE_GAME
    assert draws == []


def test_it_is_not_drawn_when_switched_off(game):
    _show(game, Game.STATE_MENU)
    corner = game.version_label.rect(game.window)
    with_label = game.window.subsurface(corner).copy()
    game.version_label.enabled = False
    try:
        game.draw()
        without = game.window.subsurface(corner).copy()
    finally:
        game.version_label.enabled = True
    assert pygame.image.tobytes(with_label, "RGB") != pygame.image.tobytes(
        without, "RGB"
    )


def _plate(game) -> pygame.Rect:
    return game.version_label.rect(game.window).inflate(*settings.VERSION_PLATE_PADDING)


def test_it_covers_no_button_on_any_menu_page(game):
    plate = _plate(game)
    for page, buttons in BUTTONS.items():
        for name, (_, rect) in buttons.items():
            assert not plate.colliderect(rect), (page, name)


def test_it_covers_no_level_select_button_or_card(game):
    plate = _plate(game)
    assert not plate.colliderect(game._renderer.back_rect())
    for i in range(len(settings.LEVELS)):
        assert not plate.colliderect(game._renderer.level_card_rect(i))
