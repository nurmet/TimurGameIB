"""
entities.py
===========
Core game entities built with OOP.

The class hierarchy itself IS the OOP lesson:
    Entity
    └── Unit
        ├── PlayerUnit
        └── EnemyUnit

Students can read this file and SEE the concepts they just learned.
"""

import pygame
import math
from src.constants import (
    TILE_SIZE, WHITE, BLACK, GOLD, CRIMSON, HEALTH_RED, HEALTH_GREEN,
    PANEL_BG, DARK_GOLD, STEEL, MIDNIGHT,
)


# ─────────────────────────────────────────────────────────────────────────────
# LESSON 1: This is a CLASS — a blueprint.
# ─────────────────────────────────────────────────────────────────────────────
class Entity:
    """
    Base class (parent) for every object that exists on the map.
    Demonstrates: Classes, __init__, attributes, methods.
    """

    def __init__(self, x: int, y: int):
        # These are INSTANCE ATTRIBUTES — each object gets its own copy.
        self.x = x          # tile column
        self.y = y          # tile row
        self.pixel_x = x * TILE_SIZE
        self.pixel_y = y * TILE_SIZE
        self.alive = True

    def get_tile_pos(self):
        """Return current tile position as a tuple."""
        return (self.x, self.y)

    def distance_to(self, other: "Entity") -> float:
        """Euclidean distance in tiles to another entity."""
        return math.hypot(self.x - other.x, self.y - other.y)

    def draw(self, surface: pygame.Surface, camera_x: int, camera_y: int):
        """Override in child classes — this is POLYMORPHISM."""
        pass


# ─────────────────────────────────────────────────────────────────────────────
# LESSON 2: INHERITANCE — Unit inherits from Entity
# ─────────────────────────────────────────────────────────────────────────────
class Unit(Entity):
    """
    A battle unit.  Inherits position logic from Entity,
    adds combat attributes and behaviour.
    """

    # Class variable — shared by ALL Unit instances (not per-object)
    unit_counter = 0

    def __init__(self, x: int, y: int, stats: dict):
        super().__init__(x, y)          # call parent __init__

        # ENCAPSULATION: HP is private — use take_damage() to change it
        self.__hp     = stats["hp"]
        self.__max_hp = stats["hp"]

        self.name     = stats["name"]
        self.attack   = stats["attack"]
        self.defense  = stats["defense"]
        self.speed    = stats["speed"]
        self.attack_range = stats["range"]
        self.color    = stats["color"]
        self.symbol   = stats.get("symbol", "?")

        self.selected     = False
        self.moved        = False
        self.attacked_turn = False

        # Animation state
        self._anim_offset_y = 0
        self._anim_tick     = 0
        self._flash_timer   = 0

        Unit.unit_counter += 1
        self.uid = Unit.unit_counter   # unique ID

    # ── Encapsulated HP access ────────────────────────────────────────────────
    def get_hp(self) -> int:
        return self.__hp

    def get_max_hp(self) -> int:
        return self.__max_hp

    def is_alive(self) -> bool:
        return self.__hp > 0

    def take_damage(self, raw_damage: int) -> int:
        """
        Apply damage reduced by defense.
        Returns actual damage dealt.
        """
        actual = max(1, raw_damage - self.defense)
        self.__hp = max(0, self.__hp - actual)
        if self.__hp == 0:
            self.alive = False
        self._flash_timer = 10
        return actual

    def heal(self, amount: int):
        self.__hp = min(self.__max_hp, self.__hp + amount)

    # ── Combat ───────────────────────────────────────────────────────────────
    def can_attack(self, target: "Unit") -> bool:
        return self.distance_to(target) <= self.attack_range

    def attack_unit(self, target: "Unit") -> dict:
        """
        Attack target. Returns a result dict (Abstraction — caller
        doesn't need to know the damage calculation details).
        """
        damage_dealt  = target.take_damage(self.attack)
        result = {
            "attacker": self.name,
            "defender": target.name,
            "damage":   damage_dealt,
            "target_hp": target.get_hp(),
            "killed":   not target.is_alive(),
        }
        return result

    # ── Movement ─────────────────────────────────────────────────────────────
    def move_to(self, tx: int, ty: int):
        self.x = tx
        self.y = ty
        self.pixel_x = tx * TILE_SIZE
        self.pixel_y = ty * TILE_SIZE
        self.moved = True

    def reset_turn(self):
        self.moved         = False
        self.attacked_turn = False

    # ── Animation ────────────────────────────────────────────────────────────
    def update(self):
        self._anim_tick += 1
        if self.selected:
            self._anim_offset_y = int(math.sin(self._anim_tick * 0.15) * 3)
        else:
            self._anim_offset_y = 0
        if self._flash_timer > 0:
            self._flash_timer -= 1

    # ── Drawing ──────────────────────────────────────────────────────────────
    def draw(self, surface: pygame.Surface, camera_x: int, camera_y: int):
        sx = self.pixel_x - camera_x
        sy = self.pixel_y - camera_y + self._anim_offset_y

        # Off-screen culling
        if sx < -TILE_SIZE or sy < -TILE_SIZE:
            return
        if sx > surface.get_width() or sy > surface.get_height():
            return

        # Flash white on hit
        draw_color = WHITE if self._flash_timer > 0 else self.color

        # Body circle
        cx = sx + TILE_SIZE // 2
        cy = sy + TILE_SIZE // 2
        radius = TILE_SIZE // 2 - 4

        pygame.draw.circle(surface, draw_color, (cx, cy), radius)

        if self.selected:
            pygame.draw.circle(surface, GOLD, (cx, cy), radius + 3, 3)

        # Type indicator (letter)
        font = pygame.font.SysFont("arial", 18, bold=True)
        letter = self.name[0]
        lbl = font.render(letter, True, BLACK)
        surface.blit(lbl, (cx - lbl.get_width() // 2,
                            cy - lbl.get_height() // 2))

        # HP bar
        bar_w = TILE_SIZE - 8
        bar_h = 5
        bx = sx + 4
        by = sy + TILE_SIZE - 8
        ratio = self.get_hp() / self.get_max_hp()
        pygame.draw.rect(surface, HEALTH_RED,   (bx, by, bar_w, bar_h))
        pygame.draw.rect(surface, HEALTH_GREEN, (bx, by, int(bar_w * ratio), bar_h))
        pygame.draw.rect(surface, BLACK,        (bx, by, bar_w, bar_h), 1)

    def get_info_lines(self) -> list:
        return [
            f"Name:   {self.name}",
            f"HP:     {self.get_hp()} / {self.get_max_hp()}",
            f"Attack: {self.attack}",
            f"Defense:{self.defense}",
            f"Speed:  {self.speed}",
            f"Range:  {self.attack_range}",
        ]


# ─────────────────────────────────────────────────────────────────────────────
# LESSON 2 continued: Two child classes, different behaviour
# ─────────────────────────────────────────────────────────────────────────────
class PlayerUnit(Unit):
    """
    Player-controlled unit. Inherits all of Unit.
    Demonstrates: child class, extra attributes, method override.
    """

    def __init__(self, x: int, y: int, stats: dict, unit_type: str):
        super().__init__(x, y, stats)
        self.unit_type = unit_type
        self.cost      = stats.get("cost", 0)
        self.team      = "player"

    def draw(self, surface, camera_x, camera_y):
        # Call parent draw, then add player indicator
        super().draw(surface, camera_x, camera_y)
        sx = self.pixel_x - camera_x
        sy = self.pixel_y - camera_y
        # Gold dot in top-right corner = player owned
        pygame.draw.circle(surface, GOLD, (sx + TILE_SIZE - 6, sy + 6), 4)


class EnemyUnit(Unit):
    """
    AI-controlled enemy. Same parent (Unit), different team & AI logic.
    Demonstrates: polymorphism — same class hierarchy, different behaviour.
    """

    def __init__(self, x: int, y: int, stats: dict, enemy_type: str):
        super().__init__(x, y, stats)
        self.enemy_type = enemy_type
        self.team       = "enemy"
        self.aggro_range = 6   # tiles before enemy starts pursuing

    def get_ai_action(self, player_units: list) -> dict:
        """
        Simple AI: find nearest player unit, move or attack.
        Returns an action dict consumed by BattleLevel.
        """
        if not player_units:
            return {"type": "idle"}

        # Find nearest alive player unit
        targets = [u for u in player_units if u.is_alive()]
        if not targets:
            return {"type": "idle"}

        nearest = min(targets, key=lambda u: self.distance_to(u))
        dist    = self.distance_to(nearest)

        if dist > self.aggro_range:
            return {"type": "idle"}

        if self.can_attack(nearest):
            return {"type": "attack", "target": nearest}

        # Move toward nearest
        dx = 0 if self.x == nearest.x else (1 if nearest.x > self.x else -1)
        dy = 0 if self.y == nearest.y else (1 if nearest.y > self.y else -1)
        # Move horizontally first
        tx = self.x + dx
        ty = self.y
        return {"type": "move", "tx": tx, "ty": ty}

    def draw(self, surface, camera_x, camera_y):
        super().draw(surface, camera_x, camera_y)
        sx = self.pixel_x - camera_x
        sy = self.pixel_y - camera_y
        # Red dot = enemy
        pygame.draw.circle(surface, CRIMSON, (sx + TILE_SIZE - 6, sy + 6), 4)