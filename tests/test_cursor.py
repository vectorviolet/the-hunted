import pygame
from pygamine import Mouse

import settings
from game import Game

STATES = (settings.CURSOR_ARROW, settings.CURSOR_HAND, settings.CURSOR_GRAB)


def _image(state):
    return pygame.image.load(settings.CURSORS[state][0])


def _opaque_in_row(image, y):
    return [x for x in range(image.get_width()) if image.get_at((x, y)).a > 0]


def test_cursor_states_are_the_arrow_hand_and_grab_with_their_hotspots():
    assert {state: spot for state, (_, spot) in settings.CURSORS.items()} == {
        settings.CURSOR_ARROW: (0, 0),
        settings.CURSOR_HAND: (8, 0),
        settings.CURSOR_GRAB: (12, 14),
    }


def test_every_hotspot_is_inside_its_image():
    for state, (_, (x, y)) in settings.CURSORS.items():
        width, height = _image(state).get_size()
        assert 0 <= x < width
        assert 0 <= y < height


def test_the_arrow_hotspot_is_on_an_opaque_tip_pixel():
    image = _image(settings.CURSOR_ARROW)

    assert image.get_at(settings.CURSORS[settings.CURSOR_ARROW][1]).a > 0


def test_the_hand_hotspot_is_on_the_top_row_fingertip():
    image = _image(settings.CURSOR_HAND)
    hot_x, hot_y = settings.CURSORS[settings.CURSOR_HAND][1]

    assert hot_y == 0
    assert hot_x in _opaque_in_row(image, 0)


def test_the_grab_hotspot_is_the_middle_of_the_closed_hand():
    image = _image(settings.CURSOR_GRAB)
    hot_x, hot_y = settings.CURSORS[settings.CURSOR_GRAB][1]
    bounds = image.get_bounding_rect()

    assert (hot_x, hot_y) == bounds.center
    assert image.get_at((hot_x, hot_y)).a > 0


def test_each_state_has_a_different_image():
    images = {pygame.image.tobytes(_image(state), "RGBA") for state in STATES}

    assert len(images) == len(STATES)


def test_game_registers_the_three_states_at_startup(monkeypatch):
    calls = []
    real = Mouse.set_cursors

    def spy(self, states, **kwargs):
        calls.append((dict(states), kwargs))
        real(self, states, **kwargs)

    monkeypatch.setattr(Mouse, "set_cursors", spy)

    game = Game()

    assert calls == [(settings.CURSORS, {})]
    assert game.mouse.cursor is None  # no software sprite cursor any more


def test_the_splash_has_no_cursor_and_the_menu_gets_the_arrow():
    game = Game()
    game.splash = None  # nothing to play; only the cursor handover is under test

    assert not pygame.mouse.get_visible()  # hidden until the splash is over

    game.show_splash()

    assert pygame.mouse.get_visible()
    assert game.mouse.cursor_state == settings.CURSOR_ARROW
