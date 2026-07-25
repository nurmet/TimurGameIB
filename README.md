# Amir Timur: Conqueror of the World 🗡️
### A Python Pygame game that teaches OOP through Timurid history

---

## Quick Start (PyCharm)

1. **Open** the `timur_game/` folder as a PyCharm project
2. **Install** the only dependency:
   ```
   pip install pygame
   ```
3. **Run** `main.py` (right-click → Run 'main')

That's it!

---

## File Structure

```
timur_game/
├── main.py              ← Start here. Entry point.
├── src/
│   ├── __init__.py
│   ├── constants.py     ← All game-wide values (good OOP practice)
│   ├── entities.py      ← Entity → Unit → PlayerUnit / EnemyUnit  (OOP hierarchy)
│   ├── tilemap.py       ← TileMap class; 3 hand-crafted battle maps
│   ├── oop_lessons.py   ← All OOP lesson content (story, code, quiz)
│   ├── ui.py            ← LessonPanel, BattleHUD, MessageLog
│   ├── battle_level.py  ← BattleLevel — full turn-based battle logic
│   ├── screens.py       ← MainMenuScreen, VictoryScreen, GameOverScreen
│   └── game.py          ← Game — the top-level state machine
└── assets/              ← (images / sounds / fonts — add your own!)
```

---

## OOP Curriculum

| Battle | Date | OOP Concept | What you learn |
|--------|------|-------------|----------------|
| Battle of the Terek River | April 1395 | **Classes & Objects** | `class`, `__init__`, attributes, methods |
| Sack of Delhi | December 1398 | **Inheritance & Polymorphism** | `super()`, method overriding, child classes |
| Battle of Ankara | July 20, 1402 | **Encapsulation & Abstraction** | `__private`, getters/setters, hiding complexity |

After the quiz in each lesson panel you play the battle.

---

## How to Play

### Lesson Panel (before each battle)
- Read each page with **Next** or **Space / Enter**
- The Code page can be **scrolled** with **↑ / ↓**
- Answer the quiz — then the battle starts!

### Battle (top-down strategy)
| Control | Action |
|---------|--------|
| **Left-click** a gold-dot unit | Select your unit |
| **Left-click** a green tile | Move selected unit |
| **Left-click** a red tile | Attack enemy on that tile |
| **Right-click** | Deselect |
| **Middle-click + drag** | Pan the camera |
| **WASD** | Pan the camera |
| **Enter** | End your turn |
| **Recruit buttons** (bottom-right) | Spend gold to add units |
| **Esc** | Back to main menu |

### Win condition
Destroy **all enemy units** on the map.

### Gold
- You start with a budget per level
- Earn **30 gold per turn**
- Spend gold on new units (Cavalry, Archer, Infantry, Elephant)

---

## Unit Roster

| Unit | HP | ATK | DEF | Speed | Range | Cost |
|------|----|-----|-----|-------|-------|------|
| Cavalry  | 120 | 25 | 10 | 3 | 1 | 50⚜ |
| Archer   | 70  | 20 | 5  | 2 | 3 | 35⚜ |
| Infantry | 100 | 18 | 15 | 2 | 1 | 30⚜ |
| Elephant | 250 | 40 | 20 | 1 | 1 | 120⚜ |

**Tip:** Archers have **range 3** — attack elephants from a safe distance!

---

## Adding Images (Optional)

If you want to draw custom images, place them in `assets/images/` and
load them in `entities.py` inside the `draw()` method:

```python
img = pygame.image.load("assets/images/cavalry.png").convert_alpha()
img = pygame.transform.scale(img, (TILE_SIZE, TILE_SIZE))
surface.blit(img, (sx, sy))
```

Suggested image names:
- `cavalry.png`   48×48 px
- `archer.png`    48×48 px
- `infantry.png`  48×48 px
- `elephant.png`  48×48 px
- `timur.png`     (main menu background or portrait)
- `terek_bg.png`  (menu card background)
- `delhi_bg.png`
- `ankara_bg.png`

---

## Extending the Game (OOP exercises!)

1. **Add a new unit type** — create a new entry in `UNIT_STATS` in `constants.py`
   and a new child class in `entities.py`. Which parent does it inherit from?

2. **Override `attack_unit()`** in your new class to do something special
   (Lesson 2 — Polymorphism).

3. **Add a healer unit** that calls `unit.heal(amount)` instead of dealing damage.

4. **Add a `Commander` class** that encapsulates a "morale" stat with `__morale`
   (Lesson 3 — Encapsulation).

---

## Historical Notes

**Amir Timur** (1336–1405), also known as Tamerlane, was a Turco-Mongol conqueror
who built one of the largest empires in history, centred on Samarkand (modern Uzbekistan).

- **Terek River (1395):** Crushed Tokhtamysh, permanently ending the Golden Horde's power.
- **Sack of Delhi (1398):** Defeated the Delhi Sultanate; the city took decades to recover.
- **Battle of Ankara (1402):** Captured Sultan Bayezid I — the only Ottoman sultan ever
  taken prisoner in battle. Europe briefly breathed a sigh of relief.

Timur died in 1405 while marching to invade China.  His dynasty, the **Timurids**,
became great patrons of art, science, and architecture — the Timurid Renaissance.

---

*Built with Python + Pygame · OOP educational game*
