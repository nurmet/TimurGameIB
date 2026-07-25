"""
tilemap.py
==========
Top-down tile map for each battle.  Encapsulates the grid,
terrain data, and rendering — callers just call map.draw() and
map.is_walkable(x, y).

OOP demonstrated: Encapsulation (private _grid), Abstraction (simple API).
"""

import pygame
import random
from src.constants import (
    TILE_SIZE, SAND, DARK_SAND, GREEN, DARK_GREEN, STEEL,
    MIDNIGHT, GOLD, WHITE, BLACK, CRIMSON,
)


# Terrain type IDs
TERRAIN_PLAIN  = 0
TERRAIN_RIVER  = 1
TERRAIN_FOREST = 2
TERRAIN_CITY   = 3
TERRAIN_DESERT = 4
TERRAIN_MOUNTAIN = 5

TERRAIN_COLORS = {
    TERRAIN_PLAIN:    (180, 200, 140),
    TERRAIN_RIVER:    (80,  130, 200),
    TERRAIN_FOREST:   (40,  110,  50),
    TERRAIN_CITY:     (160, 150, 130),
    TERRAIN_DESERT:   (210, 185, 120),
    TERRAIN_MOUNTAIN: (120, 110, 100),
}

TERRAIN_LABELS = {
    TERRAIN_PLAIN:    "Plains",
    TERRAIN_RIVER:    "River",
    TERRAIN_FOREST:   "Forest",
    TERRAIN_CITY:     "City",
    TERRAIN_DESERT:   "Desert",
    TERRAIN_MOUNTAIN: "Mountain",
}

WALKABLE = {
    TERRAIN_PLAIN:    True,
    TERRAIN_RIVER:    False,
    TERRAIN_FOREST:   True,
    TERRAIN_CITY:     True,
    TERRAIN_DESERT:   True,
    TERRAIN_MOUNTAIN: False,
}


class TileMap:
    """
    Holds the battle map grid.
    Private _grid stores raw terrain; public methods provide safe access.
    """

    def __init__(self, cols: int, rows: int, terrain_layout: list | None = None):
        self._cols = cols
        self._rows = rows
        # Private grid — encapsulated!
        self._grid = terrain_layout if terrain_layout else self._blank(cols, rows)
        self._tile_surfaces = {}   # cache rendered tiles

    # ── Private helpers ───────────────────────────────────────────────────────
    @staticmethod
    def _blank(cols, rows):
        return [[TERRAIN_PLAIN] * cols for _ in range(rows)]

    def _build_tile_surface(self, terrain_id: int) -> pygame.Surface:
        """Render a single tile once and cache it."""
        surf = pygame.Surface((TILE_SIZE, TILE_SIZE))
        base = TERRAIN_COLORS[terrain_id]
        surf.fill(base)

        # Add texture detail
        if terrain_id == TERRAIN_FOREST:
            for _ in range(6):
                rx = random.randint(4, TILE_SIZE - 8)
                ry = random.randint(4, TILE_SIZE - 8)
                pygame.draw.circle(surf, (20, 80, 20), (rx, ry), 5)
        elif terrain_id == TERRAIN_RIVER:
            for i in range(0, TILE_SIZE, 6):
                pygame.draw.line(surf, (100, 160, 220),
                                 (0, i), (TILE_SIZE, i + 3), 2)
        elif terrain_id == TERRAIN_CITY:
            pygame.draw.rect(surf, (140, 130, 110),
                             (6, 6, TILE_SIZE - 12, TILE_SIZE - 12), 0)
            pygame.draw.rect(surf, (100, 90, 80),
                             (6, 6, TILE_SIZE - 12, TILE_SIZE - 12), 2)
        elif terrain_id == TERRAIN_MOUNTAIN:
            pts = [(TILE_SIZE // 2, 4),
                   (TILE_SIZE - 6, TILE_SIZE - 6),
                   (6, TILE_SIZE - 6)]
            pygame.draw.polygon(surf, (90, 85, 80), pts)
            pygame.draw.polygon(surf, (60, 55, 50), pts, 2)
        elif terrain_id == TERRAIN_DESERT:
            for _ in range(5):
                rx = random.randint(2, TILE_SIZE - 4)
                ry = random.randint(2, TILE_SIZE - 4)
                pygame.draw.circle(surf, (190, 165, 100), (rx, ry), 3)

        # Grid line
        pygame.draw.rect(surf, (0, 0, 0, 40), (0, 0, TILE_SIZE, TILE_SIZE), 1)
        return surf

    # ── Public interface (Abstraction) ────────────────────────────────────────
    def get_terrain(self, x: int, y: int) -> int:
        if 0 <= x < self._cols and 0 <= y < self._rows:
            return self._grid[y][x]
        return -1

    def is_walkable(self, x: int, y: int) -> bool:
        t = self.get_terrain(x, y)
        return WALKABLE.get(t, False)

    def get_terrain_name(self, x: int, y: int) -> str:
        t = self.get_terrain(x, y)
        return TERRAIN_LABELS.get(t, "Unknown")

    def set_terrain(self, x: int, y: int, terrain_id: int):
        if 0 <= x < self._cols and 0 <= y < self._rows:
            self._grid[y][x] = terrain_id

    def pixel_to_tile(self, px: int, py: int, cam_x: int, cam_y: int):
        """Convert screen pixel to tile coordinates."""
        tx = (px + cam_x) // TILE_SIZE
        ty = (py + cam_y) // TILE_SIZE
        return tx, ty

    def in_bounds(self, x: int, y: int) -> bool:
        return 0 <= x < self._cols and 0 <= y < self._rows

    @property
    def cols(self): return self._cols

    @property
    def rows(self): return self._rows

    # ── Rendering ─────────────────────────────────────────────────────────────
    def draw(self, surface: pygame.Surface, camera_x: int, camera_y: int,
             highlight_tiles: set | None = None,
             attack_tiles: set | None    = None):
        """
        Draw all tiles visible on screen.
        highlight_tiles  — movement range (green tint)
        attack_tiles     — attack range  (red tint)
        """
        sw = surface.get_width()
        sh = surface.get_height()

        start_col = max(0, camera_x // TILE_SIZE)
        start_row = max(0, camera_y // TILE_SIZE)
        end_col   = min(self._cols, start_col + sw // TILE_SIZE + 2)
        end_row   = min(self._rows, start_row + sh // TILE_SIZE + 2)

        for row in range(start_row, end_row):
            for col in range(start_col, end_col):
                tid = self._grid[row][col]

                # Build / retrieve cached surface
                if tid not in self._tile_surfaces:
                    self._tile_surfaces[tid] = self._build_tile_surface(tid)

                px = col * TILE_SIZE - camera_x
                py = row * TILE_SIZE - camera_y
                surface.blit(self._tile_surfaces[tid], (px, py))

                # Overlay highlights
                pos = (col, row)
                if highlight_tiles and pos in highlight_tiles:
                    hl = pygame.Surface((TILE_SIZE, TILE_SIZE), pygame.SRCALPHA)
                    hl.fill((80, 220, 80, 80))
                    surface.blit(hl, (px, py))
                elif attack_tiles and pos in attack_tiles:
                    al = pygame.Surface((TILE_SIZE, TILE_SIZE), pygame.SRCALPHA)
                    al.fill((220, 60, 60, 80))
                    surface.blit(al, (px, py))


# ─────────────────────────────────────────────────────────────────────────────
# Pre-built maps for each level
# ─────────────────────────────────────────────────────────────────────────────

def make_terek_map() -> TileMap:
    """
    Battle of the Terek River (1395).
    River runs vertically; Bridge added at rows 8 and 9.
    """
    cols, rows = 24, 18
    P, R, F, C, D, M = (TERRAIN_PLAIN, TERRAIN_RIVER,
                         TERRAIN_FOREST, TERRAIN_CITY,
                         TERRAIN_DESERT, TERRAIN_MOUNTAIN)

    grid = [[P] * cols for _ in range(rows)]

    # River down the middle with a Bridge at row 8-9
    for row in range(rows):
        if row == 8 or row == 9:
            # These rows are now Plains (acting as a bridge/ford)
            grid[row][11] = P
            grid[row][12] = P
        else:
            grid[row][11] = R
            grid[row][12] = R

    # Forest patches
    for r in range(2, 6):
        for c in range(1, 5):
            grid[r][c] = F

    for r in range(10, 15):
        for c in range(15, 20):
            grid[r][c] = F

    # Mountains at top
    for c in range(0, cols):
        grid[0][c] = M

    # Timurid camp (city tile) left
    grid[8][4]  = C
    grid[9][4]  = C

    # Horde camp right
    grid[8][19] = C
    grid[9][19] = C

    return TileMap(cols, rows, grid)


def make_delhi_map() -> TileMap:
    """
    Sack of Delhi (1398).
    Fortified city in centre-right; desert approach.
    """
    cols, rows = 24, 18
    P, R, F, C, D, M = (TERRAIN_PLAIN, TERRAIN_RIVER,
                         TERRAIN_FOREST, TERRAIN_CITY,
                         TERRAIN_DESERT, TERRAIN_MOUNTAIN)

    grid = [[D] * cols for _ in range(rows)]

    # City block
    for r in range(5, 13):
        for c in range(14, 22):
            grid[r][c] = C

    # River along south
    for c in range(0, cols):
        grid[16][c] = R
        grid[17][c] = R

    # Forest on west flank
    for r in range(1, 8):
        for c in range(0, 5):
            grid[r][c] = F

    # Plains approach
    for r in range(7, 16):
        for c in range(4, 14):
            grid[r][c] = P

    # Timurid start
    grid[9][2]  = C
    grid[10][2] = C

    return TileMap(cols, rows, grid)


def make_ankara_map() -> TileMap:
    """
    Battle of Ankara (1402).
    Hilly terrain; mixed plains and mountains.
    """
    cols, rows = 24, 18
    P, R, F, C, D, M = (TERRAIN_PLAIN, TERRAIN_RIVER,
                         TERRAIN_FOREST, TERRAIN_CITY,
                         TERRAIN_DESERT, TERRAIN_MOUNTAIN)

    grid = [[P] * cols for _ in range(rows)]

    # Mountain ridges
    for c in range(0, cols):
        grid[0][c] = M
        grid[17][c] = M

    for r in range(3, 9):
        grid[r][8]  = M
        grid[r][9]  = M

    # River
    for r in range(9, 18):
        grid[r][6]  = R

    # Forest
    for r in range(10, 16):
        for c in range(15, 22):
            grid[r][c] = F

    # City of Ankara
    for r in range(4, 9):
        for c in range(18, 23):
            grid[r][c] = C

    # Timurid start
    grid[9][2]  = C
    grid[10][2] = C

    # Ottoman fort
    grid[6][21] = C

    return TileMap(cols, rows, grid)
