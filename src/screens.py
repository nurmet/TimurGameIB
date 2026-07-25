"""
screens.py
==========
Menu, victory, and game-over screens.
Each is a self-contained class with handle_event / update / draw.
"""

import pygame
import math
from src.constants import *
from src.ui import draw_rounded_rect, draw_text, get_font


class MainMenuScreen:
    """
    Opening screen with animated title and level selection.
    """

    def __init__(self):
        self.next_state  = None
        self.next_level  = 0
        self._tick = 0
        self._stars = [
            (
                __import__('random').randint(0, SCREEN_W),
                __import__('random').randint(0, SCREEN_H),
                __import__('random').random() * 1.5 + 0.5,
            )
            for _ in range(120)
        ]
        self._btn_rects: list[tuple] = []   # (rect, action, value)

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mx, my = event.pos
            for (rect, action, value) in self._btn_rects:
                if rect.collidepoint(mx, my):
                    if action == "play":
                        self.next_level = value
                        self.next_state = STATE_OOP_LESSON
                    elif action == "quit":
                        self.next_state = "quit"

    def update(self):
        self._tick += 1

    def draw(self, surface):
        surface.fill(MIDNIGHT)

        # Stars
        for (sx, sy, brightness) in self._stars:
            alpha = int(128 + 127 * math.sin(self._tick * 0.02 + sx))
            c = int(brightness * alpha)
            col = (min(255, c), min(255, c), min(255, int(c * 1.3)))
            pygame.draw.circle(surface, col, (sx, sy), 1)

        # Decorative horizontal lines
        for i in range(5):
            y = 120 + i * 3
            alpha = 100 - i * 20
            pygame.draw.line(surface, (int(GOLD[0] * alpha / 100),
                                       int(GOLD[1] * alpha / 100),
                                       int(GOLD[2] * alpha / 100)),
                             (80, y), (SCREEN_W - 80, y), 1)

        # Title
        f_main = get_font(52, bold=True)
        f_sub  = get_font(18)

        title_offset = int(math.sin(self._tick * 0.03) * 4)
        draw_text(surface, "AMIR TIMUR", f_main, GOLD,
                  SCREEN_W // 2, 80 + title_offset, align="center")
        draw_text(surface, "Conqueror of the World", f_sub, PALE_YELLOW,
                  SCREEN_W // 2, 148, align="center")

        # Historical quote
        quote = '"If I did not fear God, I would not have conquered the world."'
        f_quote = get_font(14)
        draw_text(surface, quote, f_quote, SAND,
                  SCREEN_W // 2, 182, align="center")

        # Divider
        pygame.draw.line(surface, DARK_GOLD,
                         (120, 215), (SCREEN_W - 120, 215), 2)

        # Subtitle
        f_inst = get_font(16, bold=True)
        draw_text(surface, "Select a Battle — Learn OOP Python along the way",
                  f_inst, LIGHT_STEEL, SCREEN_W // 2, 228, align="center")

        # Level cards
        self._btn_rects = []
        card_w  = 260
        card_h  = 180
        spacing = 32
        total_w = 3 * card_w + 2 * spacing
        start_x = SCREEN_W // 2 - total_w // 2

        battles = [
            {
                "num": "I",
                "name": "Battle of the Terek River",
                "date": "April 1395",
                "enemy": "vs Golden Horde",
                "oop": "Classes & Objects",
                "color": (180, 140, 50),
            },
            {
                "num": "II",
                "name": "Sack of Delhi",
                "date": "December 1398",
                "enemy": "vs Delhi Sultanate",
                "oop": "Inheritance & Polymorphism",
                "color": (60, 160, 90),
            },
            {
                "num": "III",
                "name": "Battle of Ankara",
                "date": "July 20, 1402",
                "enemy": "vs Ottoman Empire",
                "oop": "Encapsulation & Abstraction",
                "color": (80, 120, 200),
            },
        ]

        for i, b in enumerate(battles):
            cx = start_x + i * (card_w + spacing)
            cy = 265

            rect = pygame.Rect(cx, cy, card_w, card_h)
            hover = rect.collidepoint(pygame.mouse.get_pos())
            bg = (25, 22, 45) if not hover else (35, 30, 60)
            border = b["color"] if hover else (60, 55, 80)

            draw_rounded_rect(surface, bg, rect, radius=14)
            draw_rounded_rect(surface, None, rect, radius=14,
                              border=2, border_color=border)

            # Numeral
            f_num = get_font(32, bold=True)
            draw_text(surface, b["num"], f_num, b["color"],
                      cx + card_w // 2, cy + 12, align="center")

            # Name
            f_name = get_font(14, bold=True)
            draw_text(surface, b["name"], f_name, WHITE,
                      cx + card_w // 2, cy + 58, max_width=card_w - 20, align="center")

            # Date + enemy
            f_small = get_font(13)
            draw_text(surface, b["date"], f_small, SAND,
                      cx + card_w // 2, cy + 92, align="center")
            draw_text(surface, b["enemy"], f_small, LIGHT_STEEL,
                      cx + card_w // 2, cy + 108, align="center")

            # OOP badge
            badge_y = cy + card_h - 38
            badge_rect = pygame.Rect(cx + 10, badge_y, card_w - 20, 26)
            draw_rounded_rect(surface, (40, 30, 10), badge_rect, radius=6)
            f_oop = get_font(11, bold=True)
            draw_text(surface, f"📖  {b['oop']}", f_oop, GOLD,
                      cx + card_w // 2, badge_y + 6, align="center")

            # Play button at bottom
            play_rect = pygame.Rect(cx + 40, cy + card_h + 8, card_w - 80, 36)
            play_bg = GOLD if hover else DARK_GOLD
            draw_rounded_rect(surface, play_bg, play_rect, radius=10)
            f_play = get_font(15, bold=True)
            draw_text(surface, "PLAY", f_play, BLACK,
                      play_rect.centerx, play_rect.y + 8, align="center")

            self._btn_rects.append((play_rect, "play", i))

        # Quit button
        f_q = get_font(14)
        qr = pygame.Rect(SCREEN_W // 2 - 60, SCREEN_H - 50, 120, 32)
        draw_rounded_rect(surface, (50, 20, 20), qr, radius=8)
        draw_rounded_rect(surface, None, qr, radius=8, border=1, border_color=CRIMSON)
        draw_text(surface, "Quit", f_q, WHITE, qr.centerx, qr.y + 8, align="center")
        self._btn_rects.append((qr, "quit", 0))

        # OOP reminder
        f_tip = get_font(12)
        draw_text(surface, "Each battle teaches one OOP concept — complete all three to master the basics!",
                  f_tip, STEEL, SCREEN_W // 2, SCREEN_H - 18, align="center")


class VictoryScreen:
    """Shown after winning a level."""

    def __init__(self, level_index: int, final_level: bool = False):
        self.next_state  = None
        self._level      = level_index
        self._final      = final_level
        self._tick       = 0
        self._btn_rect   = pygame.Rect(0, 0, 0, 0)

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self._btn_rect.collidepoint(event.pos):
                if self._final:
                    self.next_state = STATE_MENU
                else:
                    self.next_state = STATE_OOP_LESSON  # next level

    def update(self):
        self._tick += 1

    def draw(self, surface):
        surface.fill(MIDNIGHT)
        self._tick += 1

        # Gold particle effect (simple)
        import random
        for _ in range(8):
            px = random.randint(0, SCREEN_W)
            py = random.randint(0, SCREEN_H // 2)
            pygame.draw.circle(surface, GOLD, (px, py), random.randint(1, 3))

        f_big = get_font(56, bold=True)
        y = 120 + int(math.sin(self._tick * 0.05) * 6)
        draw_text(surface, "VICTORY!", f_big, GOLD,
                  SCREEN_W // 2, y, align="center")

        f_med = get_font(22)
        draw_text(surface, f"Battle {self._level + 1} — {LEVEL_NAMES[self._level]}",
                  f_med, PALE_YELLOW, SCREEN_W // 2, 210, align="center")
        draw_text(surface, LEVEL_DATES[self._level], get_font(16), SAND,
                  SCREEN_W // 2, 242, align="center")

        # OOP summary
        summaries = [
            "You've learned: Classes & Objects",
            "You've learned: Inheritance & Polymorphism",
            "You've learned: Encapsulation & Abstraction",
        ]
        pygame.draw.line(surface, DARK_GOLD, (160, 280), (SCREEN_W - 160, 280), 2)
        draw_text(surface, summaries[self._level], get_font(18, bold=True), GOLD,
                  SCREEN_W // 2, 295, align="center")

        # Historical note
        notes = [
            "Timur destroyed the Golden Horde, ending its power over Russia and Central Asia.",
            "Delhi was sacked; Timur's march left the Sultanate shattered for decades.",
            "Bayezid I became the only Ottoman Sultan captured in battle. Timur's greatest triumph.",
        ]
        draw_text(surface, notes[self._level], get_font(15), LIGHT_STEEL,
                  SCREEN_W // 2, 340, max_width=680, align="center")

        # Button
        label = "Return to Menu" if self._final else "Next Battle →"
        f_btn = get_font(18, bold=True)
        bw = f_btn.size(label)[0] + 40
        br = pygame.Rect(SCREEN_W // 2 - bw // 2, 440, bw, 46)
        self._btn_rect = br
        hover = br.collidepoint(pygame.mouse.get_pos())
        draw_rounded_rect(surface, GOLD if hover else DARK_GOLD, br, radius=12)
        draw_text(surface, label, f_btn, BLACK, br.centerx, br.y + 11, align="center")


class GameOverScreen:
    """Shown when all player units are lost."""

    def __init__(self, level_index: int):
        self.next_state = None
        self._level     = level_index
        self._tick      = 0
        self._btn_rects: list[tuple] = []

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for (rect, state) in self._btn_rects:
                if rect.collidepoint(event.pos):
                    self.next_state = state

    def update(self):
        self._tick += 1

    def draw(self, surface):
        surface.fill((10, 5, 5))
        self._tick += 1

        f_big = get_font(52, bold=True)
        draw_text(surface, "DEFEAT", f_big, CRIMSON,
                  SCREEN_W // 2, 140, align="center")

        f_med = get_font(20)
        draw_text(surface, "Your army has fallen...", f_med, SAND,
                  SCREEN_W // 2, 220, align="center")
        draw_text(surface, f"Battle: {LEVEL_NAMES[self._level]}",
                  get_font(16), LIGHT_STEEL, SCREEN_W // 2, 256, align="center")

        draw_text(surface, "A great commander learns from defeat. Try again!",
                  get_font(15), STEEL, SCREEN_W // 2, 310, align="center")

        self._btn_rects = []
        labels = [("Retry Battle", STATE_OOP_LESSON), ("Main Menu", STATE_MENU)]
        for i, (label, state) in enumerate(labels):
            f_btn = get_font(16, bold=True)
            bw = f_btn.size(label)[0] + 40
            bx = SCREEN_W // 2 + (i - 0.5) * (bw + 20) - bw // 2
            br = pygame.Rect(bx, 380, bw, 42)
            self._btn_rects.append((br, state))
            hover = br.collidepoint(pygame.mouse.get_pos())
            bg = GOLD if (hover and i == 0) else (DARK_GOLD if i == 0 else (60, 20, 20))
            draw_rounded_rect(surface, bg, br, radius=10)
            draw_rounded_rect(surface, None, br, radius=10, border=2,
                              border_color=GOLD if i == 0 else CRIMSON)
            draw_text(surface, label, f_btn, BLACK if i == 0 else WHITE,
                      br.centerx, br.y + 10, align="center")
