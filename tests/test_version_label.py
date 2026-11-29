"""The version label in the menus' bottom-right corner (#38): where it shows, that it is
readable on the real menu backdrops and that it never covers a button."""

import pygame
import pytest
from pygamine import game_version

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
    """Counts the label's draws, to tell the menu screens from the round."""
    calls = []
    real = game._draw_version_label

    def counting():
        calls.append(1)
        real()

    monkeypatch.setattr(game, "_draw_version_label", counting)
    return calls


@pytest.fixture
def plate_only(game, monkeypatch):
    """The label without its glyphs (a transparent image), so a test reads what is
    really drawn behind the text: the plate over the backdrop."""
    blank = pygame.Surface(game._version_image.get_size(), pygame.SRCALPHA)
    monkeypatch.setattr(game, "_version_image", blank)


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
    """The label's color as it lands on screen (it is drawn opaque)."""
    return settings.VERSION_LABEL_COLOR


def _every_menu_screen():
    for page in MENU_PAGES:
        for two_players in (False, True):
            yield Game.STATE_MENU, page, two_players
    yield Game.STATE_LEVEL_SELECT, PAGE_MAIN, False


@pytest.mark.parametrize("state, page, two_players", list(_every_menu_screen()))
def test_the_text_is_readable_on_every_menu_screen(
    game, draws, plate_only, state, page, two_players
):
    _show(game, state, page, two_players)
    rect = game.version_label_rect()
    assert draws == [1]

    worst = min(
        contrast(_text_color(), game.window.get_at((x, y)))
        for x in range(rect.left, rect.right)
        for y in range(rect.top, rect.bottom)
    )

    assert worst >= MIN_CONTRAST


def test_the_label_shows_the_version_in_the_corner_in_pixel_font(game):
    _show(game, Game.STATE_MENU)
    rect = game.version_label_rect()

    assert game._version_text == game_version()
    assert game._version_text.startswith("v")
    assert game.window.get_rect().contains(rect)
    pixels = {
        tuple(game.window.get_at((x, y)))[:3]
        for x in range(rect.left, rect.right)
        for y in range(rect.top, rect.bottom)
    }
    # No anti-aliasing: only the text color and the plate, nothing in between.
    assert pixels == {_text_color(), settings.INK}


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


def _plate(game) -> pygame.Rect:
    return game.version_label_rect().inflate(*settings.VERSION_PLATE_PADDING)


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
