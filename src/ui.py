"""
ui.py
=====
All UI drawing: OOP lesson panels, HUD, info boxes, menus.

Demonstrates: Abstraction — callers never touch pygame.draw directly;
they just call ui.draw_lesson_panel(screen, lesson) etc.
"""

import pygame
import textwrap
from src.constants import (
    SCREEN_W, SCREEN_H,
    BLACK, WHITE, GOLD, DARK_GOLD, CRIMSON, MIDNIGHT,
    PANEL_BG, PANEL_BORDER, SAND, STEEL, PALE_YELLOW,
    HEALTH_RED, HEALTH_GREEN, LIGHT_STEEL,
)

# ── Font helper (lazy-loaded) ─────────────────────────────────────────────────

_font_cache: dict = {}

def get_font(size: int, bold: bool = False, mono: bool = False) -> pygame.font.Font:
    key = (size, bold, mono)
    if key not in _font_cache:
        if mono:
            _font_cache[key] = pygame.font.SysFont("consolas,couriernew,mono", size, bold=bold)
        else:
            _font_cache[key] = pygame.font.SysFont("georgia,serif", size, bold=bold)
    return _font_cache[key]


# ── Low-level primitives ──────────────────────────────────────────────────────

def draw_rounded_rect(surface, color, rect, radius=12, border=0, border_color=None):
    if color is not None:
        pygame.draw.rect(surface, color, rect, border_radius=radius)
    if border and border_color:
        pygame.draw.rect(surface, border_color, rect, border, border_radius=radius)


def draw_text(surface, text, font, color, x, y, max_width=0, align="left") -> int:
    """Draw text, return bottom-y.  Wraps if max_width > 0."""
    if max_width > 0:
        words = text.split()
        lines, line = [], []
        for w in words:
            test = " ".join(line + [w])
            if font.size(test)[0] <= max_width:
                line.append(w)
            else:
                if line:
                    lines.append(" ".join(line))
                line = [w]
        if line:
            lines.append(" ".join(line))
    else:
        lines = [text]

    cy = y
    for ln in lines:
        surf = font.render(ln, True, color)
        if align == "center":
            bx = x - surf.get_width() // 2
        elif align == "right":
            bx = x - surf.get_width()
        else:
            bx = x
        surface.blit(surf, (bx, cy))
        cy += surf.get_height() + 2
    return cy


# ─────────────────────────────────────────────────────────────────────────────
# OOP LESSON PANEL
# ─────────────────────────────────────────────────────────────────────────────

class LessonPanel:
    """
    Full-screen pop-up teaching one OOP concept before a level.
    Uses a multi-page design (story → explanation → code → quiz).
    """

    PAGE_STORY   = 0
    PAGE_EXPLAIN = 1
    PAGE_CODE    = 2
    PAGE_QUIZ    = 3

    def __init__(self, lesson: dict):
        self.lesson   = lesson
        self.page     = self.PAGE_STORY
        self.done     = False

        # Quiz state
        self.quiz_selected = -1
        self.quiz_answered = False
        self.quiz_correct  = False

        # Button rects (set during draw)
        self._next_rect = pygame.Rect(0, 0, 0, 0)
        self._opt_rects: list[pygame.Rect] = []

        # Scroll for code page
        self._code_scroll = 0

        # Fade-in
        self._alpha = 0

    def handle_event(self, event: pygame.event.Event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mx, my = event.pos
            if self.page == self.PAGE_QUIZ:
                for i, r in enumerate(self._opt_rects):
                    if r.collidepoint(mx, my) and not self.quiz_answered:
                        self.quiz_selected = i
                        self.quiz_answered = True
                        self.quiz_correct  = (i == self.lesson["quiz"]["answer"])
                        return
            if self._next_rect.collidepoint(mx, my):
                self._advance()
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                if self.page == self.PAGE_QUIZ and not self.quiz_answered:
                    return
                self._advance()
            if event.key == pygame.K_UP and self.page == self.PAGE_CODE:
                self._code_scroll = max(0, self._code_scroll - 20)
            if event.key == pygame.K_DOWN and self.page == self.PAGE_CODE:
                self._code_scroll += 20

    def _advance(self):
        if self.page == self.PAGE_QUIZ:
            self.done = True
        elif self.page == self.PAGE_CODE:
            self.page = self.PAGE_QUIZ
        elif self.page == self.PAGE_EXPLAIN:
            self.page = self.PAGE_CODE
        else:
            self.page = self.PAGE_EXPLAIN
        self._alpha = 0

    def update(self):
        if self._alpha < 255:
            self._alpha = min(255, self._alpha + 15)

    def draw(self, surface: pygame.Surface):
        self.update()
        # Dim background
        dim = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
        dim.fill((5, 5, 20, 200))
        surface.blit(dim, (0, 0))

        pad = 60
        panel_w = SCREEN_W - pad * 2
        panel_h = SCREEN_H - pad * 2
        panel_rect = pygame.Rect(pad, pad, panel_w, panel_h)

        draw_rounded_rect(surface, PANEL_BG, panel_rect, radius=18)
        draw_rounded_rect(surface, None, panel_rect, radius=18,
                          border=3, border_color=PANEL_BORDER)

        # Page indicator dots
        pages = ["Story", "Lesson", "Code", "Quiz"]
        dot_y = pad + 14
        for i, label in enumerate(pages):
            dot_x = SCREEN_W // 2 - (len(pages) * 70) // 2 + i * 70 + 35
            color = GOLD if i == self.page else STEEL
            pygame.draw.circle(surface, color, (dot_x, dot_y), 7)
            f = get_font(12)
            draw_text(surface, label, f, color, dot_x, dot_y + 10, align="center")

        inner_x = pad + 30
        inner_y = pad + 50
        inner_w  = panel_w - 60

        if   self.page == self.PAGE_STORY:   self._draw_story(surface, inner_x, inner_y, inner_w)
        elif self.page == self.PAGE_EXPLAIN: self._draw_explain(surface, inner_x, inner_y, inner_w)
        elif self.page == self.PAGE_CODE:    self._draw_code(surface, inner_x, inner_y, inner_w, panel_rect)
        elif self.page == self.PAGE_QUIZ:    self._draw_quiz(surface, inner_x, inner_y, inner_w)

    # ── Page renderers ────────────────────────────────────────────────────────

    def _draw_story(self, surf, x, y, w):
        lesson = self.lesson
        # Title
        f_title = get_font(28, bold=True)
        y = draw_text(surf, lesson["title"], f_title, GOLD, x + w // 2, y, align="center")
        y += 8

        # Horizontal rule
        pygame.draw.line(surf, DARK_GOLD, (x, y), (x + w, y), 2)
        y += 14

        # Concept badge
        f_badge = get_font(15, bold=True)
        badge_text = f"  {lesson['concept']}  "
        bw = f_badge.size(badge_text)[0] + 10
        badge_rect = pygame.Rect(x + w // 2 - bw // 2, y, bw, 28)
        draw_rounded_rect(surf, DARK_GOLD, badge_rect, radius=8)
        draw_text(surf, badge_text, f_badge, BLACK, badge_rect.centerx, badge_rect.y + 6, align="center")
        y += 40

        # Story paragraphs
        f_body = get_font(17)
        for para in lesson["story"].split("\n\n"):
            y = draw_text(surf, para, f_body, PALE_YELLOW, x, y, max_width=w)
            y += 12

        # Analogy
        y += 10
        pygame.draw.line(surf, DARK_GOLD, (x, y), (x + w, y), 1)
        y += 10
        f_analogy = get_font(15)
        draw_text(surf, "🔑  " + lesson["analogy"].replace("\n", "   "), f_analogy, GOLD, x, y, max_width=w)

        self._draw_next_button(surf, "Next: OOP Lesson →")

    def _draw_explain(self, surf, x, y, w):
        lesson = self.lesson
        f_title = get_font(22, bold=True)
        y = draw_text(surf, lesson["concept"], f_title, GOLD, x + w // 2, y, align="center")
        y += 10
        pygame.draw.line(surf, DARK_GOLD, (x, y), (x + w, y), 2)
        y += 20

        f_body = get_font(17)
        for para in lesson["explanation"].split("\n\n"):
            for line in para.split("\n"):
                color = GOLD if line.startswith("•") else PALE_YELLOW
                y = draw_text(surf, line, f_body, color, x, y, max_width=w)
                y += 4
            y += 8

        self._draw_next_button(surf, "Next: See the Code →")

    def _draw_code(self, surf, x, y, w, panel_rect):
        f_title = get_font(18, bold=True)
        y = draw_text(surf, "Python Code Example", f_title, GOLD, x + w // 2, y, align="center")
        y += 8
        pygame.draw.line(surf, DARK_GOLD, (x, y), (x + w, y), 2)
        y += 10

        code_rect = pygame.Rect(x, y, w, panel_rect.bottom - 100 - y)
        draw_rounded_rect(surf, (15, 15, 35), code_rect, radius=8)
        draw_rounded_rect(surf, None, code_rect, radius=8, border=2, border_color=(60, 60, 80))

        # Clip and scroll
        clip_rect = code_rect.inflate(-4, -4)
        surf.set_clip(clip_rect)

        code_lines = self.lesson["code"].split("\n")
        f_code = get_font(14, mono=True)
        line_h = f_code.get_height() + 2
        cy = code_rect.y + 8 - self._code_scroll

        for line in code_lines:
            if cy + line_h >= code_rect.y and cy < code_rect.bottom:
                # Syntax colour hints
                color = (200, 200, 200)
                stripped = line.lstrip()
                if stripped.startswith("#"):
                    color = (100, 200, 120)
                elif stripped.startswith("class ") or stripped.startswith("def "):
                    color = (150, 150, 255)
                elif stripped.startswith("self."):
                    color = (255, 200, 100)
                elif stripped.startswith("print(") or stripped.startswith("super("):
                    color = (255, 160, 80)
                elif stripped.startswith('"""') or stripped.startswith("'"):
                    color = (160, 220, 160)
                surf.blit(f_code.render(line, True, color), (code_rect.x + 10, cy))
            cy += line_h

        surf.set_clip(None)

        # Scroll hint
        f_hint = get_font(12)
        draw_text(surf, "↑↓  to scroll", f_hint, STEEL, x + w, code_rect.bottom + 4, align="right")

        self._draw_next_button(surf, "Next: Quiz →")

    def _draw_quiz(self, surf, x, y, w):
        lesson = self.lesson
        quiz   = lesson["quiz"]

        f_title = get_font(20, bold=True)
        y = draw_text(surf, "Quick Quiz!", f_title, GOLD, x + w // 2, y, align="center")
        y += 12
        pygame.draw.line(surf, DARK_GOLD, (x, y), (x + w, y), 2)
        y += 20

        f_q = get_font(18, bold=True)
        y = draw_text(surf, quiz["question"], f_q, PALE_YELLOW, x, y, max_width=w)
        y += 20

        self._opt_rects = []
        f_opt = get_font(16)
        for i, opt in enumerate(quiz["options"]):
            rect = pygame.Rect(x, y, w, 44)
            self._opt_rects.append(rect)

            if self.quiz_answered:
                if i == quiz["answer"]:
                    bg = (30, 130, 60)
                    border = (60, 220, 100)
                elif i == self.quiz_selected:
                    bg = (130, 30, 30)
                    border = (220, 60, 60)
                else:
                    bg = (30, 30, 50)
                    border = (60, 60, 80)
            elif i == self.quiz_selected:
                bg = (60, 50, 20)
                border = GOLD
            else:
                bg = (30, 30, 50)
                border = (80, 80, 110)

            draw_rounded_rect(surf, bg, rect, radius=8)
            draw_rounded_rect(surf, None, rect, radius=8, border=2, border_color=border)
            label = f"  {'ABCD'[i]}.  {opt}"
            draw_text(surf, label, f_opt, WHITE, rect.x + 10, rect.y + 12)

            y += 54

        if self.quiz_answered:
            y += 8
            if self.quiz_correct:
                msg, col = "✓  Correct! Excellent, commander!", (60, 220, 100)
            else:
                correct_text = quiz["options"][quiz["answer"]]
                msg, col = f"✗  Answer: {correct_text}", (220, 80, 80)
            f_res = get_font(17, bold=True)
            draw_text(surf, msg, f_res, col, x + w // 2, y, align="center")
            self._draw_next_button(surf, "Begin the Battle! ⚔")
        else:
            f_hint = get_font(13)
            draw_text(surf, "Select an answer above", f_hint, STEEL, x + w // 2, y + 10, align="center")

    def _draw_next_button(self, surf, label="Continue →"):
        f = get_font(16, bold=True)
        tw = f.size(label)[0]
        btn_w = tw + 40
        btn_h = 40
        bx = SCREEN_W // 2 - btn_w // 2
        by = SCREEN_H - 80
        rect = pygame.Rect(bx, by, btn_w, btn_h)
        self._next_rect = rect

        mx, my = pygame.mouse.get_pos()
        hover = rect.collidepoint(mx, my)
        bg = GOLD if hover else DARK_GOLD
        draw_rounded_rect(surf, bg, rect, radius=10)
        draw_text(surf, label, f, BLACK, rect.centerx, rect.y + 10, align="center")


# ─────────────────────────────────────────────────────────────────────────────
# HUD (in-battle overlay)
# ─────────────────────────────────────────────────────────────────────────────

class BattleHUD:
    """
    In-battle heads-up display: turn info, selected unit info, buttons.
    """

    def __init__(self):
        self._end_turn_rect  = pygame.Rect(0, 0, 0, 0)
        self._recruit_rects: list[pygame.Rect] = []

    def draw(self, surface: pygame.Surface,
             level_name: str,
             turn: int,
             turn_phase: str,
             gold: int,
             selected_unit=None,
             recruit_options: list | None = None):

        sw, sh = surface.get_width(), surface.get_height()

        # ── Top bar ───────────────────────────────────────────────────────────
        top_bar = pygame.Rect(0, 0, sw, 44)
        draw_rounded_rect(surface, PANEL_BG, top_bar, radius=0)
        pygame.draw.line(surface, PANEL_BORDER, (0, 44), (sw, 44), 2)

        f_title = get_font(14, bold=True)
        draw_text(surface, level_name, f_title, GOLD, 10, 12)

        f_turn = get_font(14)
        draw_text(surface, f"Turn {turn}  |  Phase: {turn_phase}", f_turn,
                  LIGHT_STEEL, sw // 2, 13, align="center")

        f_gold = get_font(14, bold=True)
        draw_text(surface, f"⚜  Gold: {gold}", f_gold, GOLD, sw - 10, 13, align="right")

        # ── Bottom panel ──────────────────────────────────────────────────────
        panel_h = 110
        panel_rect = pygame.Rect(0, sh - panel_h, sw, panel_h)
        draw_rounded_rect(surface, PANEL_BG, panel_rect, radius=0)
        pygame.draw.line(surface, PANEL_BORDER, (0, sh - panel_h), (sw, sh - panel_h), 2)

        # Selected unit info
        if selected_unit:
            info_lines = selected_unit.get_info_lines()
            f_info = get_font(13)
            iy = sh - panel_h + 10
            col1_x = 10
            col2_x = 200
            for i, ln in enumerate(info_lines):
                tx = col1_x if i < 3 else col2_x
                ty = iy + (i % 3) * 19
                color = GOLD if i == 0 else PALE_YELLOW
                draw_text(surface, ln, f_info, color, tx, ty)
        else:
            f_hint = get_font(13)
            draw_text(surface, "Click a unit to select it", f_hint, STEEL, 10, sh - panel_h + 30)

        # End-turn button
        f_btn = get_font(14, bold=True)
        et_label = "End Turn →"
        et_w = f_btn.size(et_label)[0] + 30
        et_rect = pygame.Rect(sw - et_w - 10, sh - panel_h + 30, et_w, 38)
        self._end_turn_rect = et_rect
        mx, my = pygame.mouse.get_pos()
        hover = et_rect.collidepoint(mx, my)
        draw_rounded_rect(surface, GOLD if hover else DARK_GOLD, et_rect, radius=8)
        draw_text(surface, et_label, f_btn, BLACK, et_rect.centerx, et_rect.y + 10, align="center")

        # Recruit options
        self._recruit_rects = []
        if recruit_options:
            rx = sw - et_w - 10
            ry = sh - panel_h + 75
            for opt in recruit_options:
                cost = opt.get("cost", 0)
                name = opt.get("name", "?")
                label = f"{name[0:8]}  ⚜{cost}"
                rw = f_btn.size(label)[0] + 20
                rect = pygame.Rect(rx - rw - 4, ry, rw, 28)
                self._recruit_rects.append((rect, opt))
                can_afford = gold >= cost
                bg = (30, 80, 30) if can_afford else (60, 30, 30)
                draw_rounded_rect(surface, bg, rect, radius=6)
                draw_rounded_rect(surface, None, rect, radius=6, border=1,
                                  border_color=GOLD if can_afford else STEEL)
                draw_text(surface, label, f_btn, WHITE if can_afford else STEEL,
                          rect.centerx, rect.y + 5, align="center")
                rx -= rw + 8

    @property
    def end_turn_rect(self):
        return self._end_turn_rect

    @property
    def recruit_rects(self):
        return self._recruit_rects


# ─────────────────────────────────────────────────────────────────────────────
# Message log
# ─────────────────────────────────────────────────────────────────────────────

class MessageLog:
    """Shows recent battle messages in the corner."""

    def __init__(self, max_messages=6):
        self._messages: list[tuple[str, tuple]] = []  # (text, color)
        self._max = max_messages

    def add(self, text: str, color=(220, 220, 220)):
        self._messages.append((text, color))
        if len(self._messages) > self._max:
            self._messages.pop(0)

    def draw(self, surface: pygame.Surface):
        f = get_font(12)
        x = 10
        y = 55
        for text, color in self._messages:
            surf = f.render(text, True, color)
            bg = pygame.Surface((surf.get_width() + 6, surf.get_height() + 2), pygame.SRCALPHA)
            bg.fill((0, 0, 0, 120))
            surface.blit(bg, (x - 3, y - 1))
            surface.blit(surf, (x, y))
            y += surf.get_height() + 3