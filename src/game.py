import logging
import random

import pygame
from pygamine import Application, PillStyle, VersionLabelStyle, web
from pygamine import Mouse
from pygamine import SplashScreen, standard_splash_media
from pygamine.app import logs
import settings
from audio import AudioManager
from combat import CombatSystem
from countdown import END_FRAME
from entities import Player, level_platforms
from input_handler import AIInputHandler, KeyboardInputHandler
from menu import (
    IDLE,
    PAGE_CREDITS,
    PAGE_MAIN,
    PAGE_MODE,
    PAGE_SETTINGS,
    PAGE_THANKS,
    SCROLL_STEP,
    Menu,
)
from debug_borders import (
    Box,
    box_at,
    draw_boxes,
    game_boxes,
    level_select_boxes,
    menu_boxes,
)
from renderer import GameRenderer
from world import GameWorld

logger = logging.getLogger(__name__)

LEFT_BUTTON = 1  # the only mouse button that presses menu buttons and level cards


class Game(Application):
    STATE_MENU = "menu"
    STATE_LEVEL_SELECT = "level_select"
    STATE_GAME = "game"

    def __init__(self) -> None:
        pygame.mixer.pre_init(44100, -16, 2, 1024 * 3)
        _mouse = Mouse()

        super().__init__(
            size=(settings.VIRTUAL_W, settings.VIRTUAL_H),
            title=settings.TITLE,
            fps=settings.FPS,
            mouse=_mouse,
            fixed_aspect=True,
            # The engine sets it before the first set_mode(), where X11 and macOS apply it.
            window_icon=settings.WINDOW_ICON,
            # The game has no saves, so "private windows don't keep your progress" is false.
            private_window_notice=False,
        )
        # The OS draws the cursor (it never lags a frame behind the mouse); pygamine scales it
        # with the window. Hidden until the splash is over: the splash has no cursor.
        _mouse.set_cursors(settings.CURSORS)
        _mouse.set_cursor_visible(False)

        # The engine's notice pill (the F11 label) in the game's font and palette, with
        # hard-edged text (pixel-font rule).
        self.notice_slot.style = PillStyle(
            font=pygame.font.Font(settings.UI_FONT, settings.VERSION_LABEL_FONT_SIZE),
            text_color=settings.BONE,
            background=(*settings.INK, 230),
            padding=(16, 8),
            corner_radius=6,
            antialias=False,
        )
        # The version in the menus' corner: the engine's label, hard-edged (pixel-font rule)
        # and opaque; `_draw_version_label` puts the game's INK plate behind it. Reading the
        # text now makes a bundle without pyproject.toml fail at start-up (game_version()
        # raises) instead of at the first menu frame.
        self.version_label.style = VersionLabelStyle(
            font_file=settings.UI_FONT,
            font_size=settings.VERSION_LABEL_FONT_SIZE,
            color=settings.VERSION_LABEL_COLOR,
            opacity=255,
            margin=settings.VERSION_LABEL_MARGIN,
            antialias=False,
        )
        self.version_label.enabled = True
        if not self.version_label.text.startswith("v"):
            raise RuntimeError(f"Unexpected game version {self.version_label.text!r}")

        # fixed_aspect=True locks self.window to (VIRTUAL_W, VIRTUAL_H) --
        # Hunted's entire layout (platforms, HUD, buttons) is hand-authored
        # in those fixed pixel coordinates, so everything draws directly
        # onto self.window; Application itself letterboxes/pillarboxes it
        # onto the real display and keeps self.mouse.position remapped
        # into this same space, so no separate canvas/present/mouse-remap
        # step is needed here anymore (see the previous, hand-rolled
        # _fit_rect/_present_canvas/_authored_mouse_pos this replaced).

        # The splash decodes its video frames on a thread; the browser build has
        # none and goes straight to the menu (Application skips a None splash).
        if not web.is_web():
            self.splash = SplashScreen(standard_splash_media(), skip_completely=True)

        self._world = GameWorld(
            window_w=settings.VIRTUAL_W, window_h=settings.VIRTUAL_H
        )
        self._world.platforms = level_platforms(0)

        self._menu = Menu(settings.VIRTUAL_W, settings.VIRTUAL_H, self.mouse)
        self._audio = AudioManager()
        self._renderer = GameRenderer(self.window, self._world)
        self._combat = CombatSystem(self._world)

        self._font_hud = pygame.font.Font(settings.UI_FONT, 16)
        self._score_surfs: list[pygame.Surface] = []

        self._current_level = 0
        self._state = self.STATE_MENU
        self._vampire: Player | None = None
        self._peasant: Player | None = None
        self._countdown = IDLE
        self._intro_seq = random.choice((1, 2, 3))
        self._intro_flag = False

        self._p1 = self._make_player(
            (self._world.platforms[1].x - 64 + 18, settings.FLOOR_Y), "R"
        )
        self._p2 = self._make_player(
            (
                self._world.platforms[0].x + self._world.platforms[0].width - 17,
                settings.FLOOR_Y,
            ),
            "L",
            is_p2=True,
        )
        self._p1.left = True
        self._p1.be_peasant()
        self._p2.be_peasant()
        self._bind_ai()
        self._refresh_scores()

    # ------------------------------------------------------------------ helpers

    def _make_player(self, location, control: str, is_p2: bool = False) -> Player:
        if not self._world.two_players:
            handler = AIInputHandler() if is_p2 else KeyboardInputHandler("RL")
        else:
            handler = KeyboardInputHandler(control)
        return Player(self._world, location, handler)

    def _bind_ai(self) -> None:
        if isinstance(self._p2._input, AIInputHandler):
            self._p2._input.bind(self._p2, self._p1)

    def _refresh_scores(self) -> None:
        self._score_surfs = [
            self._font_hud.render(f"P1  {self._p1.score}", False, settings.BONE),
            self._font_hud.render(f"P2  {self._p2.score}", False, settings.BONE),
        ]

    def _reset_players(self) -> None:
        self._p1 = self._make_player(
            (self._world.platforms[1].x - 64 + 18, settings.FLOOR_Y), "R"
        )
        self._p2 = self._make_player(
            (
                self._world.platforms[0].x + self._world.platforms[0].width - 17,
                settings.FLOOR_Y,
            ),
            "L",
            is_p2=True,
        )
        self._p1.left = True
        self._p1.be_peasant()
        self._p2.be_peasant()
        self._bind_ai()
        self._intro_seq = random.choice((1, 2, 3))
        self._intro_flag = False
        self._refresh_scores()

    # -------------------------------------------------------- Application overrides

    def show_splash(self) -> None:
        super().show_splash()
        self.mouse.set_cursor_state(settings.CURSOR_ARROW)
        self.mouse.set_cursor_visible(True)
        # Only now: the splash plays the publisher clip's own audio first.
        self._audio.play_menu()

    def _handle_core_event(self, event: pygame.event.Event) -> None:
        # Closing the window always quits, from any page or state; only Esc goes back.
        if event.type == pygame.QUIT:
            if self._state == self.STATE_GAME:
                self._log_match_end()
            super().on_exit_request()
        else:
            super()._handle_core_event(event)

    def on_exit_request(self) -> None:
        """Esc: go back one page, like a BACK button. On the main
        menu that is EXIT. In the game it returns to the main menu."""
        if self._state == self.STATE_GAME:
            self._log_match_end()
            self._audio.stop_game()
            self._world.bullets.clear()
            self._back_to_menu(PAGE_MAIN)
        elif self._state == self.STATE_LEVEL_SELECT:
            self._back_to_menu(PAGE_MODE)
        else:
            self._menu_back()

    def _back_to_menu(self, page: str) -> None:
        """Leaves the level select or the game for the menu's `page`, with its music."""
        self._reset_players()
        self._audio.play_menu()
        self._countdown = IDLE
        self._menu.go_to(page)
        self._state = self.STATE_MENU

    def handle_event(self, event: pygame.event.Event) -> None:
        if self._state == self.STATE_MENU:
            self._handle_menu_event(event)
        elif self._state == self.STATE_LEVEL_SELECT:
            self._handle_level_select_event(event)

    def update(self) -> None:
        if self._state == self.STATE_MENU:
            self._update_menu()
        elif self._state == self.STATE_LEVEL_SELECT:
            self._update_level_select()
        elif self._state == self.STATE_GAME:
            self._update_game()

    def draw(self) -> None:
        pos = self.mouse.position
        if self._state == self.STATE_MENU:
            p2 = self._p2 if self._world.two_players else None
            self._menu.draw(self.window, self._countdown, self._p1, p2)
            if self._countdown == IDLE:  # not over the countdown that starts a round
                self._draw_version_label()
        elif self._state == self.STATE_LEVEL_SELECT:
            self._renderer.draw_level_select(pos, pygame.mouse.get_pressed()[0])
            self._draw_version_label()
        elif self._state == self.STATE_GAME:
            assert self._vampire is not None
            self._renderer.draw_game(
                self._p1,
                self._p2,
                self._vampire,
                self._current_level,
                self._score_surfs,
            )

    def draw_debug_borders(self) -> None:
        """F2: outlines the rects of the current screen (see `debug_borders.py`)."""
        assert self.mouse is not None
        draw_boxes(self.window, self._debug_boxes(), self.mouse.position)

    def debug_lines(self) -> list[str]:
        """F1: the screen and how many of what it holds."""
        lines = [f"Screen: {self._state}"]
        if self._state == self.STATE_MENU:
            lines.append(
                f"Page: {self._menu.page}, buttons: {len(self._menu.button_rects())}"
            )
        elif self._state == self.STATE_LEVEL_SELECT:
            lines.append(f"Level cards: {len(settings.LEVELS)}")
        else:
            lines.append(
                f"Level: {self._current_level + 1}, platforms: "
                f"{len(self._world.platforms)}, bullets: {len(self._world.bullets)}"
            )
        assert self.mouse is not None
        hovered = box_at(self._debug_boxes(), self.mouse.position)
        lines.append(f"Hovered box: {hovered.name if hovered else '-'}")
        return lines

    def _debug_boxes(self) -> list[Box]:
        if self._state == self.STATE_MENU:
            p2 = self._p2 if self._world.two_players else None
            return menu_boxes(self._menu, self._countdown == IDLE, self._p1, p2)
        if self._state == self.STATE_LEVEL_SELECT:
            return level_select_boxes(self._renderer, len(settings.LEVELS))
        style = settings.LEVELS[self._current_level]["style"]
        return game_boxes(self._world, self._renderer.ground(style), self._p1, self._p2)

    def _draw_version_label(self) -> None:
        """The version in the bottom-right corner of a menu page, on a dark plate: the
        backdrop under it (stone ground, bright brick edges) is too uneven for any one text
        color to reach WCAG 4.5:1. Called by the menu screens only, never during a round."""
        rect = self.version_label.rect(self.window)
        plate = rect.inflate(*settings.VERSION_PLATE_PADDING)
        pygame.draw.rect(self.window, settings.INK, plate, border_radius=3)
        self.version_label.draw(self.window)

    # -------------------------------------------------------------------- menu

    def _handle_menu_event(self, event: pygame.event.Event) -> None:
        if self._countdown != IDLE:
            return  # the page's buttons are gone while the countdown runs
        if event.type == pygame.MOUSEBUTTONUP and event.button == LEFT_BUTTON:
            name = self._menu.button_at(self.mouse.position)
            if name is not None:
                self._press_menu_button(name)
        elif self._menu.page == PAGE_CREDITS:
            if event.type == pygame.MOUSEWHEEL:
                self._menu.scroll_by(-event.y * SCROLL_STEP)
            elif event.type == pygame.KEYDOWN and event.key in (
                pygame.K_UP,
                pygame.K_DOWN,
            ):
                self._menu.scroll_by(
                    SCROLL_STEP if event.key == pygame.K_DOWN else -SCROLL_STEP
                )

    def _press_menu_button(self, name: str) -> None:
        page = self._menu.page
        if name == "back":
            self._menu_back()
        elif page == PAGE_MAIN:
            self._press_main_button(name)
        elif page == PAGE_SETTINGS:
            logs.open_logs_folder()
        elif page == PAGE_MODE:
            self._start_mode(two_players=name == "pvp")
        else:  # the popup's "leave a comment or rating" link
            web.open_in_new_tab(settings.ITCH_URL)

    def _press_main_button(self, name: str) -> None:
        if name == "play":
            self._menu.go_to(PAGE_MODE)
        elif name == "credits":
            self._menu.go_to(PAGE_CREDITS)
        elif name == "settings":
            self._menu.go_to(PAGE_SETTINGS)
        else:
            self._exit_game()

    def _start_mode(self, two_players: bool) -> None:
        """VS AI or PVP was picked: set the controls and start the countdown."""
        self._world.two_players = two_players
        self._p1.control = "R" if two_players else "RL"
        if two_players:
            self._p2.control = "L"
        self._countdown = 0

    def _menu_back(self) -> None:
        """BACK or Esc on a menu page: one page up (the main menu for every page above it).
        On the main menu, EXIT."""
        if self._menu.page == PAGE_MAIN:
            self._exit_game()
        else:
            self._countdown = IDLE  # Esc during the countdown cancels it
            self._menu.go_to(PAGE_MAIN)

    def _exit_game(self) -> None:
        """EXIT, or Esc on the main menu. The browser build can't close its tab, so it shows
        the "Thanks for playing" popup instead of quitting."""
        if web.is_web():
            self._menu.go_to(PAGE_THANKS)
        else:
            super().on_exit_request()

    def _update_menu(self) -> None:
        self._menu.update_pointer(self.mouse.position, pygame.mouse.get_pressed()[0])
        self._step_intro()

        if self._countdown < IDLE:
            self._countdown += 1
        if self._countdown == END_FRAME:
            self._audio.pause_all()
            self._audio.stop_menu()
            self._state = self.STATE_LEVEL_SELECT

    def _step_intro(self) -> None:
        if self._world.two_players:
            if self._intro_seq == 1:
                self._p1.intro_jump()
                if self._p1.y <= settings.FLOOR_Y - 150:
                    self._intro_flag = True
                if self._intro_flag:
                    self._p2.intro_jump()
            elif self._intro_seq == 2:
                self._p1.intro_jump()
                self._p2.intro_jump()
            else:
                self._p2.intro_jump()
                if self._p2.y <= settings.FLOOR_Y - 150:
                    self._intro_flag = True
                if self._intro_flag:
                    self._p1.intro_jump()
        else:
            self._p1.intro_jump()

    # ---------------------------------------------------------------- level select

    def _update_level_select(self) -> None:
        pos = self.mouse.position
        any_hover = self._renderer.back_rect().collidepoint(pos) or any(
            self._renderer.level_card_rect(i).collidepoint(pos)
            for i in range(len(settings.LEVELS))
        )
        self.mouse.set_cursor_state(
            settings.CURSOR_HAND if any_hover else settings.CURSOR_ARROW
        )

    def _handle_level_select_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.MOUSEBUTTONUP and event.button == LEFT_BUTTON:
            pos = self.mouse.position
            if self._renderer.back_rect().collidepoint(pos):
                self._back_to_menu(PAGE_MODE)
                return
            for i in range(len(settings.LEVELS)):
                if self._renderer.level_card_rect(i).collidepoint(pos):
                    self._current_level = i
                    self._world.platforms = level_platforms(i)
                    self._reset_players()
                    self._enter_game()
                    return

    # ---------------------------------------------------------------------- game

    def _enter_game(self) -> None:
        for p in (self._p1, self._p2):
            p.y = settings.FLOOR_Y
            p.vel_y = p.vel_x = 0.0
            p.on_ground = True
            p.hp = settings.MAX_HP

        self._audio.play_game()

        vampire = random.choice((self._p1, self._p2))
        vampire.be_vampire()
        self._vampire = vampire
        self._peasant = self._p2 if vampire is self._p1 else self._p1

        self.mouse.set_cursor_state(settings.CURSOR_ARROW)
        self._state = self.STATE_GAME
        logger.info(
            "Match started: %s on %s, P%d is the vampire",
            "PVP" if self._world.two_players else "VS AI",
            settings.LEVELS[self._current_level]["name"],
            1 if vampire is self._p1 else 2,
        )

    def _log_match_end(self) -> None:
        logger.info("Match ended: score P1 %d, P2 %d", self._p1.score, self._p2.score)

    def _update_game(self) -> None:
        self._p1.update()
        self._p2.update()
        assert self._vampire is not None and self._peasant is not None
        winner = self._combat.resolve(self._vampire, self._peasant)
        if winner is not None:
            winner.score += 1
            logger.info(
                "Round won by P%d (%s), score P1 %d, P2 %d",
                1 if winner is self._p1 else 2,
                "vampire" if winner is self._vampire else "peasant",
                self._p1.score,
                self._p2.score,
            )
            self._vampire, self._peasant = self._combat.begin_round(
                self._vampire, self._p1, self._p2
            )
            self._refresh_scores()
