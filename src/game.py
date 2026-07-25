"""
game.py
=======
The main Game class — a finite-state machine that ties every other
class together.

States:
    menu → oop_lesson → battle → victory / game_over → (next level or menu)

This is itself an OOP example: Game encapsulates all state transitions
and exposes only .run() to the caller.
"""

import pygame
import sys
from src.constants      import *
from src.oop_lessons    import LESSONS
from src.ui             import LessonPanel
from src.battle_level   import BattleLevel
from src.screens        import MainMenuScreen, VictoryScreen, GameOverScreen


class Game:
    """
    Top-level controller.

    Attributes:
        _screen   — the pygame display surface (private, encapsulated)
        _clock    — pygame Clock
        _state    — current game state string
        _level    — which of the 3 levels we are on (0, 1, 2)

    The run() method is the only public interface needed.
    Everything else is an implementation detail.
    """

    def __init__(self, screen: pygame.Surface, clock: pygame.time.Clock):
        self._screen = screen
        self._clock  = clock
        self._state  = STATE_MENU
        self._level  = 0

        # Active scene objects (only one lives at a time)
        self._menu_screen:   MainMenuScreen | None = None
        self._lesson_panel:  LessonPanel    | None = None
        self._battle_level:  BattleLevel    | None = None
        self._victory_screen:VictoryScreen  | None = None
        self._gameover_screen:GameOverScreen| None = None

        self._goto_menu()

    # ── State transitions ─────────────────────────────────────────────────────

    def _goto_menu(self):
        self._state       = STATE_MENU
        self._menu_screen = MainMenuScreen()

    def _goto_lesson(self, level_index: int):
        self._state        = STATE_OOP_LESSON
        self._level        = level_index
        lesson_data        = LESSONS[level_index]
        self._lesson_panel = LessonPanel(lesson_data)

    def _goto_battle(self):
        self._state        = STATE_BATTLE
        self._battle_level = BattleLevel(self._level)

    def _goto_victory(self):
        final = (self._level == 2)
        self._state          = STATE_VICTORY
        self._victory_screen = VictoryScreen(self._level, final_level=final)

    def _goto_game_over(self):
        self._state            = STATE_GAME_OVER
        self._gameover_screen  = GameOverScreen(self._level)

    # ── Main loop ─────────────────────────────────────────────────────────────

    def run(self):
        """Entry point — blocks until the game exits."""
        while True:
            dt = self._clock.tick(FPS)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    if self._state != STATE_MENU:
                        self._goto_menu()
                    else:
                        pygame.quit()
                        sys.exit()
                self._handle_event(event)

            self._update()
            self._draw()
            pygame.display.flip()

    # ── Per-state event routing ───────────────────────────────────────────────

    def _handle_event(self, event: pygame.event.Event):
        if self._state == STATE_MENU and self._menu_screen:
            self._menu_screen.handle_event(event)

        elif self._state == STATE_OOP_LESSON and self._lesson_panel:
            self._lesson_panel.handle_event(event)

        elif self._state == STATE_BATTLE and self._battle_level:
            self._battle_level.handle_event(event)

        elif self._state == STATE_VICTORY and self._victory_screen:
            self._victory_screen.handle_event(event)

        elif self._state == STATE_GAME_OVER and self._gameover_screen:
            self._gameover_screen.handle_event(event)

    # ── Per-state update ──────────────────────────────────────────────────────

    def _update(self):
        if self._state == STATE_MENU and self._menu_screen:
            self._menu_screen.update()
            if self._menu_screen.next_state == STATE_OOP_LESSON:
                self._goto_lesson(self._menu_screen.next_level)
            elif self._menu_screen.next_state == "quit":
                pygame.quit()
                sys.exit()

        elif self._state == STATE_OOP_LESSON and self._lesson_panel:
            self._lesson_panel.update()
            if self._lesson_panel.done:
                self._goto_battle()

        elif self._state == STATE_BATTLE and self._battle_level:
            self._battle_level.update()
            if self._battle_level.is_complete:
                if self._battle_level.player_won:
                    self._goto_victory()
                else:
                    self._goto_game_over()

        elif self._state == STATE_VICTORY and self._victory_screen:
            self._victory_screen.update()
            if self._victory_screen.next_state == STATE_OOP_LESSON:
                # Advance to next level
                self._goto_lesson(self._level + 1)
            elif self._victory_screen.next_state == STATE_MENU:
                self._goto_menu()

        elif self._state == STATE_GAME_OVER and self._gameover_screen:
            self._gameover_screen.update()
            if self._gameover_screen.next_state == STATE_OOP_LESSON:
                self._goto_lesson(self._level)   # retry same level
            elif self._gameover_screen.next_state == STATE_MENU:
                self._goto_menu()

    # ── Per-state draw ────────────────────────────────────────────────────────

    def _draw(self):
        self._screen.fill(MIDNIGHT)

        if   self._state == STATE_MENU        and self._menu_screen:
            self._menu_screen.draw(self._screen)

        elif self._state == STATE_OOP_LESSON  and self._lesson_panel:
            # Draw a blurred battle map hint behind? — just fill for clarity.
            self._screen.fill(MIDNIGHT)
            self._lesson_panel.draw(self._screen)

        elif self._state == STATE_BATTLE      and self._battle_level:
            self._battle_level.draw(self._screen)

        elif self._state == STATE_VICTORY     and self._victory_screen:
            self._victory_screen.draw(self._screen)

        elif self._state == STATE_GAME_OVER   and self._gameover_screen:
            self._gameover_screen.draw(self._screen)
