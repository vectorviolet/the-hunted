"""The session logs (#57): the entry points start them, the Settings page opens their folder
and a match leaves its start, rounds and end in them. The log files and the crash box are
pygamine's (`pygamine.app.logs`), tested there."""

import logging
import os
import runpy
import sys
import types
from pathlib import Path

import pygame
import pytest
from pygamine import game_version
from pygamine.app import logs

from game import Game
from menu import IDLE, PAGE_MAIN, PAGE_SETTINGS

ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture
def game():
    return Game()


def can_open(monkeypatch, answer):
    monkeypatch.setattr(logs, "can_open_logs_folder", lambda: answer)


def click(game_, name):
    game_.mouse.position = game_._menu.button_rects()[name].center
    game_.handle_event(pygame.event.Event(pygame.MOUSEBUTTONUP, button=1))


def test_settings_holds_a_logs_button_that_opens_the_folder(game, monkeypatch):
    can_open(monkeypatch, True)
    opened = []
    monkeypatch.setattr(logs, "open_logs_folder", lambda: opened.append(True))
    assert list(game._menu.button_rects()) == ["play", "credits", "exit", "settings"]

    click(game, "settings")
    assert game._menu.page == PAGE_SETTINGS
    assert list(game._menu.button_rects()) == ["logs", "back"]
    game.update()
    game.draw()

    click(game, "logs")
    assert opened == [True]
    assert game._menu.page == PAGE_SETTINGS

    click(game, "back")
    assert game._menu.page == PAGE_MAIN


def test_esc_leaves_the_settings_page(game, monkeypatch):
    can_open(monkeypatch, True)
    click(game, "settings")

    game._handle_core_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE))

    assert game._menu.page == PAGE_MAIN


def test_without_a_logs_folder_there_is_no_settings_or_logs_button(game, monkeypatch):
    can_open(monkeypatch, False)
    settings_corner = (20, 520)

    assert list(game._menu.button_rects()) == ["play", "credits", "exit"]
    assert game._menu.button_at(settings_corner) is None
    game._menu.go_to(PAGE_SETTINGS)
    assert list(game._menu.button_rects()) == ["back"]


def test_a_match_logs_its_start_rounds_and_end(game, monkeypatch, caplog):
    caplog.set_level(logging.INFO, logger="game")
    game._world.two_players = True
    game._current_level = 1
    game._reset_players()
    game._enter_game()
    vampire = game._vampire
    number = 1 if vampire is game._p1 else 2
    monkeypatch.setattr(game._combat, "resolve", lambda v, p: vampire)

    game._update_game()
    game.on_exit_request()

    score = f"P1 {int(number == 1)}, P2 {int(number == 2)}"
    assert caplog.messages == [
        f"Match started: PVP on Towers, P{number} is the vampire",
        f"Round won by P{number} (vampire), score {score}",
        f"Match ended: score {score}",
    ]


def test_closing_the_window_in_a_match_logs_its_end(game, monkeypatch, caplog):
    caplog.set_level(logging.INFO, logger="game")
    monkeypatch.setattr(game, "exit", lambda: None)
    game._enter_game()
    caplog.clear()

    game._handle_core_event(pygame.event.Event(pygame.QUIT))

    assert caplog.messages == ["Match ended: score P1 0, P2 0"]


def test_leaving_the_menu_logs_no_match_end(game, caplog):
    caplog.set_level(logging.INFO, logger="game")
    game._state = Game.STATE_LEVEL_SELECT
    game._countdown = IDLE

    game.on_exit_request()

    assert caplog.messages == []


def test_the_desktop_entry_starts_the_log_and_runs_guarded(monkeypatch):
    calls = []
    monkeypatch.setattr(logs, "setup", lambda *args: calls.append(("setup", args)))
    monkeypatch.setattr(logs, "run_guarded", lambda main: calls.append(("run", main)))
    monkeypatch.setattr(sys, "path", list(sys.path))
    monkeypatch.chdir(ROOT)

    runpy.run_path(str(ROOT / "__main__.py"), run_name="__main__")

    assert calls[0] == ("setup", ("the-hunted", game_version()))
    assert calls[1][0] == "run"
    assert calls[1][1].__name__ == "main"


def test_the_web_entry_starts_the_log_before_the_game(monkeypatch):
    calls = []

    async def run_async():
        calls.append("run_async")

    monkeypatch.setattr(logs, "setup", lambda game, version: calls.append(game))
    monkeypatch.setattr(logs, "run_guarded", lambda main: pytest.fail("not async"))
    browser_game = types.SimpleNamespace(run_async=run_async)
    fake = types.SimpleNamespace(Game=lambda: browser_game)
    monkeypatch.setitem(sys.modules, "game", fake)
    monkeypatch.setattr(sys, "path", list(sys.path))
    # The staged entry sits at the bundle's root; in the repo it must not move the cwd.
    monkeypatch.setattr(os, "chdir", lambda path: None)

    runpy.run_path(str(ROOT / "web" / "main.py"))

    assert calls == ["the-hunted", "run_async"]
