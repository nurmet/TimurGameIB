"""
battle_level.py
===============
Core turn-based battle logic.  Each BattleLevel is a self-contained
object (good OOP practice!).

Turn structure:
  PLAYER PHASE → ENEMY PHASE → repeat until victory / defeat
"""

import pygame
import random
from src.constants import *
from src.entities  import PlayerUnit, EnemyUnit
from src.tilemap   import TileMap, make_terek_map, make_delhi_map, make_ankara_map
from src.ui        import BattleHUD, MessageLog


# ─────────────────────────────────────────────────────────────────────────────
# Level configurations
# ─────────────────────────────────────────────────────────────────────────────

LEVEL_CONFIGS = [
    # Level 0 — Terek River
    {
        "map_factory": make_terek_map,
        "player_starts": [
            (3, 7, "cavalry"), (3, 9, "archer"),
            (4, 8, "infantry"), (2, 6, "cavalry"),
        ],
        "enemy_spawns": [
            (19, 6, "horde_cavalry"), (19, 9, "horde_cavalry"),
            (20, 7, "horde_archer"), (20, 10, "horde_archer"),
            (21, 8, "horde_cavalry"),
        ],
        "enemy_reinforcement_turns": [4, 7],
        "player_gold": 120,
        "win_condition": "eliminate_all",
        "description": (
            "Tokhtamysh's Golden Horde masses on the east bank.\n"
            "Cross the Terek and destroy his forces!"
        ),
    },
    # Level 1 — Delhi
    {
        "map_factory": make_delhi_map,
        "player_starts": [
            (2, 8, "cavalry"), (2, 10, "archer"),
            (3, 9, "infantry"), (1, 7, "archer"),
        ],
        "enemy_spawns": [
            (15, 6, "delhi_elephant"), (16, 9, "delhi_elephant"),
            (14, 7, "delhi_infantry"), (15, 10, "delhi_infantry"),
            (17, 8, "delhi_infantry"),
        ],
        "enemy_reinforcement_turns": [3, 6],
        "player_gold": 200,
        "win_condition": "eliminate_all",
        "description": (
            "The Delhi Sultanate's war elephants guard the city gates.\n"
            "Use ranged fire to weaken them before closing in!"
        ),
    },
    # Level 2 — Ankara
    {
        "map_factory": make_ankara_map,
        "player_starts": [
            (2, 8, "cavalry"), (2, 10, "archer"),
            (3, 9, "cavalry"), (1, 7, "infantry"),
            (3, 11, "elephant"),
        ],
        "enemy_spawns": [
            (19, 5, "ottoman_janissary"), (20, 6, "ottoman_janissary"),
            (18, 7, "ottoman_cavalry"),  (21, 5, "ottoman_cavalry"),
            (20, 8, "ottoman_janissary"),
        ],
        "enemy_reinforcement_turns": [3, 5, 8],
        "player_gold": 280,
        "win_condition": "eliminate_all",
        "description": (
            "Sultan Bayezid I commands the Ottoman Empire at Ankara.\n"
            "Victory here will make Timur master of the known world!"
        ),
    },
]

# Enemy type → stats key mapping
ENEMY_TYPE_KEYS = {
    "horde_cavalry":     "horde_cavalry",
    "horde_archer":      "horde_archer",
    "delhi_elephant":    "delhi_elephant",
    "delhi_infantry":    "delhi_infantry",
    "ottoman_janissary": "ottoman_janissary",
    "ottoman_cavalry":   "ottoman_cavalry",
}

RECRUIT_TYPES = ["cavalry", "archer", "infantry", "elephant"]


class BattleLevel:
    """
    Encapsulates a complete battle.

    Public interface (Abstraction):
        .handle_event(event)
        .update()
        .draw(surface)
        .is_complete → bool
        .player_won  → bool
    """

    PHASE_PLAYER = "Player"
    PHASE_ENEMY  = "Enemy"
    PHASE_ANIM   = "Animation"

    def __init__(self, level_index: int):
        cfg  = LEVEL_CONFIGS[level_index]
        self._level_index = level_index
        self._map: TileMap = cfg["map_factory"]()
        self._hud          = BattleHUD()
        self._log          = MessageLog()

        self._turn       = 1
        self._phase      = self.PHASE_PLAYER
        self._gold       = cfg["player_gold"]
        self._win_cond   = cfg["win_condition"]
        self._reinf_turns = cfg["enemy_reinforcement_turns"]

        # Camera
        self._cam_x = 0
        self._cam_y = 0
        self._dragging = False
        self._drag_start = (0, 0)
        self._cam_drag_origin = (0, 0)

        # Units
        self._player_units: list[PlayerUnit] = []
        self._enemy_units:  list[EnemyUnit]  = []
        self._selected:  PlayerUnit | None   = None
        self._highlight_tiles: set  = set()
        self._attack_tiles:    set  = set()

        # Outcome
        self.is_complete = False
        self.player_won  = False

        # Enemy AI turn timer
        self._enemy_queue: list[EnemyUnit] = []
        self._enemy_timer = 0

        # Combat animation flash
        self._combat_flash = 0
        self._combat_msg   = ""

        self._spawn_player_units(cfg["player_starts"])
        self._spawn_enemy_units(cfg["enemy_spawns"])

        self._log.add(cfg["description"].split("\n")[0], GOLD)

    # ── Spawning ──────────────────────────────────────────────────────────────

    def _spawn_player_units(self, spawns):
        for (x, y, utype) in spawns:
            stats = dict(UNIT_STATS[utype])
            unit  = PlayerUnit(x, y, stats, utype)
            self._player_units.append(unit)

    def _spawn_enemy_units(self, spawns):
        for (x, y, etype) in spawns:
            stats = dict(ENEMY_STATS[etype])
            unit  = EnemyUnit(x, y, stats, etype)
            self._enemy_units.append(unit)

    # ── Event handling ────────────────────────────────────────────────────────

    def handle_event(self, event: pygame.event.Event):
        if self._phase != self.PHASE_PLAYER:
            return

        if event.type == pygame.MOUSEBUTTONDOWN:
            mx, my = event.pos
            if my < 44 or my > pygame.display.get_surface().get_height() - 110:
                pass  # HUD area — check buttons
            else:
                if event.button == 1:
                    self._handle_click(mx, my)
                elif event.button == 3:
                    # Right-click deselect
                    self._deselect()
            if event.button == 2:
                self._dragging = True
                self._drag_start = (mx, my)
                self._cam_drag_origin = (self._cam_x, self._cam_y)

            # End turn button
            if self._hud.end_turn_rect.collidepoint(mx, my):
                self._end_player_turn()

            # Recruit buttons
            for (rect, opt) in self._hud.recruit_rects:
                if rect.collidepoint(mx, my):
                    self._try_recruit(opt["type"])

        if event.type == pygame.MOUSEBUTTONUP:
            if event.button == 2:
                self._dragging = False

        if event.type == pygame.MOUSEMOTION:
            if self._dragging:
                dx = event.pos[0] - self._drag_start[0]
                dy = event.pos[1] - self._drag_start[1]
                self._cam_x = max(0, self._cam_drag_origin[0] - dx)
                self._cam_y = max(0, self._cam_drag_origin[1] - dy)

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RETURN:
                self._end_player_turn()
            # WASD camera
            if event.key == pygame.K_a: self._cam_x = max(0, self._cam_x - TILE_SIZE)
            if event.key == pygame.K_d: self._cam_x += TILE_SIZE
            if event.key == pygame.K_w: self._cam_y = max(0, self._cam_y - TILE_SIZE)
            if event.key == pygame.K_s: self._cam_y += TILE_SIZE

    def _handle_click(self, mx: int, my: int):
        tx, ty = self._map.pixel_to_tile(mx, my, self._cam_x, self._cam_y)

        # If a unit is already selected, check move/attack
        if self._selected:
            # Attack?
            target = self._enemy_at(tx, ty)
            if target and (tx, ty) in self._attack_tiles:
                self._do_attack(self._selected, target)
                return

            # Move?
            if (tx, ty) in self._highlight_tiles and not self._selected.moved:
                self._selected.move_to(tx, ty)
                self._log.add(f"{self._selected.name} moved.", PALE_YELLOW)
                self._update_highlights()
                return

            # Deselect then re-select
            self._deselect()

        # Select player unit
        unit = self._player_at(tx, ty)
        if unit and not unit.attacked_turn:
            self._selected = unit
            unit.selected  = True
            self._update_highlights()
        else:
            self._deselect()

    def _player_at(self, x, y) -> PlayerUnit | None:
        for u in self._player_units:
            if u.is_alive() and u.x == x and u.y == y:
                return u
        return None

    def _enemy_at(self, x, y) -> EnemyUnit | None:
        for u in self._enemy_units:
            if u.is_alive() and u.x == x and u.y == y:
                return u
        return None

    def _deselect(self):
        if self._selected:
            self._selected.selected = False
        self._selected         = None
        self._highlight_tiles  = set()
        self._attack_tiles     = set()

    def _update_highlights(self):
        """Compute walkable move tiles and attackable enemy tiles."""
        self._highlight_tiles = set()
        self._attack_tiles    = set()
        if not self._selected:
            return

        u = self._selected
        speed = u.speed if not u.moved else 0

        # BFS for movement
        from collections import deque
        visited = {(u.x, u.y): 0}
        queue   = deque([(u.x, u.y, 0)])
        occupied = {(p.x, p.y) for p in self._player_units + self._enemy_units if p.is_alive()}

        while queue:
            cx, cy, dist = queue.popleft()
            if dist < speed:
                for dx, dy in [(1,0),(-1,0),(0,1),(0,-1)]:
                    nx, ny = cx + dx, cy + dy
                    if (nx, ny) in visited:
                        continue
                    if not self._map.is_walkable(nx, ny):
                        continue
                    if (nx, ny) in occupied and (nx, ny) != (u.x, u.y):
                        continue
                    visited[(nx, ny)] = dist + 1
                    queue.append((nx, ny, dist + 1))
                    self._highlight_tiles.add((nx, ny))

        # Attack range from current OR any reachable position
        all_positions = {(u.x, u.y)} | self._highlight_tiles
        for (px, py) in all_positions:
            for eu in self._enemy_units:
                if eu.is_alive():
                    import math
                    if math.hypot(px - eu.x, py - eu.y) <= u.attack_range:
                        self._attack_tiles.add((eu.x, eu.y))

    def _do_attack(self, attacker: PlayerUnit, target: EnemyUnit):
        result = attacker.attack_unit(target)
        attacker.attacked_turn = True
        self._log.add(
            f"{attacker.name} → {target.name}: -{result['damage']} dmg",
            GOLD
        )
        if result["killed"]:
            self._log.add(f"  {target.name} defeated!", CRIMSON)
            self._enemy_units = [u for u in self._enemy_units if u.is_alive()]
        self._deselect()
        self._check_win_conditions()

    def _end_player_turn(self):
        self._deselect()
        self._phase = self.PHASE_ENEMY
        self._enemy_queue = [u for u in self._enemy_units if u.is_alive()]
        self._enemy_timer = 0
        self._log.add("── Enemy phase ──", CRIMSON)

    def _try_recruit(self, unit_type: str):
        stats = UNIT_STATS.get(unit_type)
        if not stats:
            return
        cost = stats["cost"]
        if self._gold < cost:
            self._log.add("Not enough gold!", CRIMSON)
            return
        # Place near first player unit
        if self._player_units:
            anchor = self._player_units[0]
            for dx, dy in [(0,1),(1,0),(-1,0),(0,-1),(1,1),(-1,-1)]:
                tx, ty = anchor.x + dx, anchor.y + dy
                if self._map.is_walkable(tx, ty) and not self._player_at(tx, ty):
                    self._gold -= cost
                    unit = PlayerUnit(tx, ty, dict(stats), unit_type)
                    self._player_units.append(unit)
                    self._log.add(f"Recruited {stats['name']}!", GOLD)
                    return
        self._log.add("No space to recruit here!", STEEL)

    # ── Update ────────────────────────────────────────────────────────────────

    def update(self):
        for u in self._player_units + self._enemy_units:
            u.update()

        if self._phase == self.PHASE_ENEMY:
            self._update_enemy_phase()

    def _update_enemy_phase(self):
        self._enemy_timer += 1
        if self._enemy_timer < 30:  # short delay between enemy moves
            return
        self._enemy_timer = 0

        if not self._enemy_queue:
            # Enemy turn done
            self._start_new_turn()
            return

        enemy = self._enemy_queue.pop(0)
        if not enemy.is_alive():
            return

        action = enemy.get_ai_action(self._player_units)

        if action["type"] == "attack":
            target = action["target"]
            result = enemy.attack_unit(target)
            self._log.add(
                f"Enemy {enemy.name} hits {target.name}: -{result['damage']}",
                CRIMSON
            )
            if result["killed"]:
                self._log.add(f"  {target.name} lost!", HEALTH_RED)
                self._player_units = [u for u in self._player_units if u.is_alive()]

        elif action["type"] == "move":
            tx, ty = action["tx"], action["ty"]
            if self._map.is_walkable(tx, ty):
                # Check not occupied
                blocked = any(u.x == tx and u.y == ty
                              for u in self._player_units + self._enemy_units
                              if u is not enemy and u.is_alive())
                if not blocked:
                    enemy.move_to(tx, ty)

        self._check_win_conditions()

    def _start_new_turn(self):
        self._turn += 1
        self._gold += 30   # income per turn
        for u in self._player_units:
            u.reset_turn()
        for u in self._enemy_units:
            u.reset_turn()
        self._phase = self.PHASE_PLAYER
        self._log.add(f"── Turn {self._turn} — Your move ──", PALE_YELLOW)

        # Reinforcements
        if self._turn in self._reinf_turns:
            cfg = LEVEL_CONFIGS[self._level_index]
            spawns = cfg["enemy_spawns"][-2:]   # re-send last 2 enemies
            for (x, y, etype) in spawns:
                stats = dict(ENEMY_STATS[etype])
                unit  = EnemyUnit(x, y, stats, etype)
                self._enemy_units.append(unit)
            self._log.add("Enemy reinforcements arrive!", CRIMSON)

    def _check_win_conditions(self):
        enemies_alive  = [u for u in self._enemy_units if u.is_alive()]
        players_alive  = [u for u in self._player_units if u.is_alive()]

        if not players_alive:
            self.is_complete = True
            self.player_won  = False

        if self._win_cond == "eliminate_all" and not enemies_alive:
            self.is_complete = True
            self.player_won  = True

    # ── Drawing ───────────────────────────────────────────────────────────────

    def draw(self, surface: pygame.Surface):
        surface.fill(MIDNIGHT)

        self._map.draw(
            surface, self._cam_x, self._cam_y,
            highlight_tiles=self._highlight_tiles,
            attack_tiles=self._attack_tiles,
        )

        for u in self._enemy_units:
            if u.is_alive():
                u.draw(surface, self._cam_x, self._cam_y)

        for u in self._player_units:
            if u.is_alive():
                u.draw(surface, self._cam_x, self._cam_y)

        # Recruit options (right side of HUD)
        recruit_opts = []
        for utype in RECRUIT_TYPES:
            s = UNIT_STATS[utype]
            recruit_opts.append({"type": utype, "name": s["name"], "cost": s["cost"]})

        self._hud.draw(
            surface,
            level_name    = LEVEL_NAMES[self._level_index] + "  |  " + LEVEL_DATES[self._level_index],
            turn          = self._turn,
            turn_phase    = self._phase,
            gold          = self._gold,
            selected_unit = self._selected,
            recruit_options = recruit_opts,
        )

        self._log.draw(surface)
