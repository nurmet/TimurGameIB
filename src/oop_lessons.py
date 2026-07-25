"""
oop_lessons.py
==============
All OOP lesson content shown in pop-up panels before each level.

Each lesson teaches one core OOP concept and ties it directly to
game mechanics — so theory instantly makes sense in context.
"""

# ─────────────────────────────────────────────────────────────────────────────
# Lesson structure:
#   title        — heading shown in panel
#   concept      — OOP topic (e.g. "Classes & Objects")
#   story        — 2-3 sentences of historical context
#   explanation  — plain-English OOP explanation
#   code         — runnable Python snippet illustrating the concept
#   analogy      — one-liner linking code to the battle
#   quiz         — question + 4 options + correct index (0-based)
# ─────────────────────────────────────────────────────────────────────────────

LESSONS = [

    # ── LEVEL 1 : Battle of the Terek River ──────────────────────────────────
    {
        "level": 0,
        "title":   "Battle of the Terek River — April 1395",
        "concept": "OOP Concept 1: Classes & Objects",
        "story": (
            "Amir Timur (Tamerlane) crushed Tokhtamysh of the Golden Horde "
            "on the banks of the Terek River, destroying the Horde's power "
            "forever. Timur commanded his army like a master architect — "
            "every soldier had a defined role, attributes, and behaviour.\n\n"
            "In Python we describe things the same way: with CLASSES."
        ),
        "explanation": (
            "A CLASS is a blueprint. An OBJECT is a real thing built from that blueprint.\n\n"
            "• class Soldier:  ← the blueprint\n"
            "• timur_guard = Soldier(...)  ← a real object\n\n"
            "Every soldier in Timur's army had the SAME attributes "
            "(name, hp, attack) but DIFFERENT values — just like Python objects "
            "created from the same class."
        ),
        "code": """\
# ── OOP Lesson 1: Classes & Objects ──────────────
class Soldier:
    \"\"\"Blueprint for any warrior in Timur's army.\"\"\"

    def __init__(self, name, hp, attack):
        # __init__ is the CONSTRUCTOR — called when
        # you create a new Soldier object.
        self.name   = name    # attribute
        self.hp     = hp      # attribute
        self.attack = attack  # attribute

    def describe(self):
        \"\"\"A METHOD — behaviour belonging to Soldier.\"\"\"
        print(f"{self.name}: HP={self.hp} ATK={self.attack}")


# Creating OBJECTS from the class
guard    = Soldier("Palace Guard",   100, 20)
archer   = Soldier("Timurid Archer",  70, 18)

guard.describe()   # Palace Guard: HP=100 ATK=20
archer.describe()  # Timurid Archer: HP=70 ATK=18
""",
        "analogy": (
            "Timur's army scroll = the Class.\n"
            "Each actual soldier that marches = an Object."
        ),
        "quiz": {
            "question": "What is a Python CLASS?",
            "options": [
                "A running program",
                "A blueprint for creating objects",
                "A list of numbers",
                "A type of loop",
            ],
            "answer": 1,
        },
        "pages": 3,   # number of 'slides' in the panel
    },

    # ── LEVEL 2 : Sack of Delhi ───────────────────────────────────────────────
    {
        "level": 1,
        "title":   "Sack of Delhi — December 1398",
        "concept": "OOP Concept 2: Inheritance & Polymorphism",
        "story": (
            "Timur swept into the Delhi Sultanate with a force that included "
            "cavalry, archers, AND fearsome war elephants. Each unit type "
            "shared common traits but had its own special abilities.\n\n"
            "This is exactly what INHERITANCE and POLYMORPHISM give us in Python."
        ),
        "explanation": (
            "INHERITANCE lets a child class reuse code from a parent class.\n"
            "POLYMORPHISM means child classes can override parent behaviour.\n\n"
            "• class Unit:  ← parent (shared traits)\n"
            "• class Elephant(Unit):  ← child (adds trunk-charge!)\n\n"
            "All units share attack(), but an Elephant's attack() is different "
            "from a Cavalry's attack() — same name, different behaviour."
        ),
        "code": """\
# ── OOP Lesson 2: Inheritance & Polymorphism ─────
class Unit:
    \"\"\"Parent class — all battle units share this.\"\"\"

    def __init__(self, name, hp, attack):
        self.name   = name
        self.hp     = hp
        self.attack = attack

    def attack_enemy(self, enemy):
        damage = self.attack
        enemy.hp -= damage
        print(f"{self.name} hits {enemy.name} for {damage}!")


class Elephant(Unit):
    \"\"\"Child class — inherits Unit, adds trunk charge.\"\"\"

    def __init__(self, name, hp, attack, riders):
        super().__init__(name, hp, attack)  # call parent
        self.riders = riders                # extra attribute

    # OVERRIDE — same method name, different behaviour
    def attack_enemy(self, enemy):
        damage = self.attack * 2   # elephants hit HARD
        enemy.hp -= damage
        print(f"{self.name} CHARGES {enemy.name} for {damage}!")


# Polymorphism in action — same call, different result
infantry = Unit("Delhi Infantry", 90, 15)
elephant = Elephant("War Elephant", 250, 40, riders=3)
target   = Unit("Timurid Scout", 80, 10)

infantry.attack_enemy(target)  # normal hit
elephant.attack_enemy(target)  # charge hit x2
""",
        "analogy": (
            "Unit class = Timur's general orders (shared rules).\n"
            "Elephant class = specialised unit that follows orders differently."
        ),
        "quiz": {
            "question": "What does 'super().__init__(...)' do in a child class?",
            "options": [
                "Deletes the parent class",
                "Calls the parent class constructor to set up shared attributes",
                "Creates a new object",
                "Prints to the screen",
            ],
            "answer": 1,
        },
        "pages": 3,
    },

    # ── LEVEL 3 : Battle of Ankara ───────────────────────────────────────────
    {
        "level": 2,
        "title":   "Battle of Ankara — July 20, 1402",
        "concept": "OOP Concepts 3 & 4: Encapsulation & Abstraction",
        "story": (
            "At Ankara, Timur captured Sultan Bayezid I of the Ottoman Empire — "
            "the only Ottoman sultan ever taken prisoner. Timur's genius was "
            "hiding battle plans from the enemy while revealing only what each "
            "commander needed to know.\n\n"
            "Python calls this ENCAPSULATION (hiding data) and ABSTRACTION "
            "(showing only what matters)."
        ),
        "explanation": (
            "ENCAPSULATION: keep internal data private with _ or __.\n"
            "• self.__hp  ←  outsiders can't change this directly\n"
            "• Use methods (get_hp / take_damage) to control access.\n\n"
            "ABSTRACTION: hide complexity behind simple interfaces.\n"
            "• You call unit.move(dx, dy) — you don't care HOW it moves.\n\n"
            "Timur's generals didn't need to know every detail of the plan — "
            "they just needed clear orders (the interface)."
        ),
        "code": """\
# ── OOP Lessons 3 & 4: Encapsulation & Abstraction
class Commander:
    \"\"\"Encapsulated: outsiders cannot break internal state.\"\"\"

    def __init__(self, name, hp):
        self.name  = name
        self.__hp  = hp      # __ makes it PRIVATE

    # Public interface — controlled access
    def get_hp(self):
        return self.__hp

    def take_damage(self, amount):
        \"\"\"Validate before changing private data.\"\"\"
        if amount < 0:
            print("Damage can't be negative!")
            return
        self.__hp = max(0, self.__hp - amount)
        print(f"{self.name} has {self.__hp} HP left.")

    def is_alive(self):
        return self.__hp > 0


class Battle:
    \"\"\"Abstraction — users call fight(), not individual steps.\"\"\"

    def fight(self, attacker, defender, damage):
        \"\"\"One simple call hides all the complexity.\"\"\"
        print(f"--- {attacker.name} attacks {defender.name}! ---")
        defender.take_damage(damage)
        if not defender.is_alive():
            print(f"{defender.name} has fallen!")


timur   = Commander("Amir Timur",  300)
bayezid = Commander("Bayezid I",   200)

battle = Battle()
battle.fight(timur, bayezid, 80)   # Abstracted call
battle.fight(timur, bayezid, 130)

# Can we cheat? Try to set HP directly:
# bayezid.__hp = 9999  ← AttributeError! Encapsulation works.
""",
        "analogy": (
            "Encapsulation = Timur's sealed battle orders (no peeking!).\n"
            "Abstraction = Generals follow 'Charge!' without knowing tactics."
        ),
        "quiz": {
            "question": "What does name mangling (__attribute) do in Python?",
            "options": [
                "Makes the attribute faster",
                "Deletes the attribute after use",
                "Makes the attribute private so it can't be accessed directly from outside",
                "Converts the attribute to a string",
            ],
            "answer": 2,
        },
        "pages": 3,
    },
]
