"""
constants.py
============
All game-wide constants. Centralising them here is good OOP practice —
one place to change a value and it updates everywhere.
"""

# ── Screen ──────────────────────────────────────────────────────────────────
SCREEN_W = 1024
SCREEN_H = 768
FPS      = 60
TITLE    = "Amir Timur: Conqueror of the World"

# ── Colours (R, G, B) ────────────────────────────────────────────────────────
BLACK        = (0,   0,   0)
WHITE        = (255, 255, 255)
GOLD         = (212, 175, 55)
DARK_GOLD    = (150, 120, 30)
CRIMSON      = (180,  20,  20)
DARK_RED     = (100,  10,  10)
SAND         = (210, 190, 140)
DARK_SAND    = (160, 140,  90)
MIDNIGHT     = (15,  15,  40)
STEEL        = (100, 110, 130)
LIGHT_STEEL  = (180, 190, 210)
GREEN        = (60,  160,  60)
DARK_GREEN   = (20,   80,  20)
PALE_YELLOW  = (255, 245, 180)
PANEL_BG     = (20,  18,  35)
PANEL_BORDER = (180, 140,  50)
HEALTH_RED   = (200,  40,  40)
HEALTH_GREEN = (40,  200,  80)
BLUE         = (50,  100, 200)
LIGHT_BLUE   = (120, 170, 255)

# ── Tile sizes ───────────────────────────────────────────────────────────────
TILE_SIZE = 48

# ── Game states ──────────────────────────────────────────────────────────────
STATE_MENU         = "menu"
STATE_OOP_LESSON   = "oop_lesson"
STATE_BATTLE       = "battle"
STATE_VICTORY      = "victory"
STATE_GAME_OVER    = "game_over"
STATE_WIN          = "win"

# ── Levels ───────────────────────────────────────────────────────────────────
LEVEL_TEREK  = 0
LEVEL_DELHI  = 1
LEVEL_ANKARA = 2

LEVEL_NAMES = [
    "Battle of the Terek River",
    "Sack of Delhi",
    "Battle of Ankara",
]

LEVEL_DATES = [
    "April 1395",
    "December 1398",
    "July 20, 1402",
]

LEVEL_ENEMIES = [
    "Golden Horde (Tokhtamysh)",
    "Delhi Sultanate (Nasir-ud-Din Mahmud)",
    "Ottoman Empire (Bayezid I)",
]

# ── Unit stats ───────────────────────────────────────────────────────────────
UNIT_STATS = {
    "cavalry": {
        "name": "Timurid Cavalry",
        "hp": 120, "attack": 25, "defense": 10,
        "speed": 3,  "range": 1,  "cost": 50,
        "color": GOLD,
        "symbol": "⚔",
    },
    "archer": {
        "name": "Timurid Archer",
        "hp": 70,  "attack": 20, "defense": 5,
        "speed": 2,  "range": 3,  "cost": 35,
        "color": LIGHT_BLUE,
        "symbol": "🏹",
    },
    "elephant": {
        "name": "War Elephant",
        "hp": 250, "attack": 40, "defense": 20,
        "speed": 1,  "range": 1,  "cost": 120,
        "color": STEEL,
        "symbol": "🐘",
    },
    "infantry": {
        "name": "Timurid Infantry",
        "hp": 100, "attack": 18, "defense": 15,
        "speed": 2,  "range": 1,  "cost": 30,
        "color": LIGHT_STEEL,
        "symbol": "🛡",
    },
}

ENEMY_STATS = {
    # Terek River — Golden Horde
    "horde_cavalry": {
        "name": "Horde Cavalry",
        "hp": 110, "attack": 22, "defense": 8,
        "speed": 3,  "range": 1,
        "color": CRIMSON, "symbol": "⚔",
    },
    "horde_archer": {
        "name": "Horde Archer",
        "hp": 65,  "attack": 18, "defense": 4,
        "speed": 2,  "range": 3,
        "color": DARK_RED, "symbol": "🏹",
    },
    # Delhi — Elephant corps
    "delhi_elephant": {
        "name": "Delhi War Elephant",
        "hp": 220, "attack": 35, "defense": 18,
        "speed": 1,  "range": 1,
        "color": DARK_GREEN, "symbol": "🐘",
    },
    "delhi_infantry": {
        "name": "Delhi Infantry",
        "hp": 90,  "attack": 15, "defense": 12,
        "speed": 2,  "range": 1,
        "color": GREEN, "symbol": "🛡",
    },
    # Ankara — Ottoman janissaries
    "ottoman_janissary": {
        "name": "Janissary",
        "hp": 130, "attack": 28, "defense": 18,
        "speed": 2,  "range": 2,
        "color": BLUE, "symbol": "⚔",
    },
    "ottoman_cavalry": {
        "name": "Ottoman Sipahi",
        "hp": 115, "attack": 24, "defense": 10,
        "speed": 3,  "range": 1,
        "color": LIGHT_BLUE, "symbol": "🏹",
    },
}
