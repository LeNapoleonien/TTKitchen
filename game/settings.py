"""
settings.py
-----------
All the game's constants in one place.

Cleanliness rule: no "magic value" (a number written inline) should be scattered
across the rest of the code. Colors, sizes, timings: everything lives here.

NOTE ON FULLSCREEN
------------------
The game is DRAWN onto a fixed-size logical surface (GAME_W x GAME_H), then that
surface is SCALED UP to fill the real screen. Huge benefit: all layout (positions,
sizes) is computed at a single known resolution, and fullscreen "just works" on
any monitor without recomputing anything. This is a very common technique.
"""

# ---------------------------------------------------------------------------
# LOGICAL RESOLUTION (the one we always draw on, never changes)
# ---------------------------------------------------------------------------
GAME_W = 1280          # game surface width
GAME_H = 720           # game surface height
FPS = 60
TITLE = "T&T Kitchen"

# Aliases for code that referred to WIDTH/HEIGHT.
WIDTH = GAME_W
HEIGHT = GAME_H

# Default window at launch (windowed mode); F toggles fullscreen.
WINDOWED_SIZE = (1280, 720)
START_FULLSCREEN = False

# ---------------------------------------------------------------------------
# PALETTE (cohesive: warm dark background + tomato-red / mustard-yellow accents)
# ---------------------------------------------------------------------------
# Backgrounds and surfaces
BG_TOP = (28, 26, 38)          # top of the background gradient
BG_BOTTOM = (44, 38, 52)       # bottom of the background gradient
COUNTER = (74, 52, 40)         # counter wood
COUNTER_DARK = (58, 40, 30)    # counter shadow
COUNTER_TOP = (96, 68, 50)     # counter light edge

CARD = (250, 244, 232)         # cream of the customer panels
CARD_EDGE = (228, 216, 196)    # card border
PANEL = (38, 34, 46)           # kitchen panel
PANEL_LIGHT = (52, 46, 62)

# Text
INK = (46, 38, 34)             # dark text on cream
INK_SOFT = (120, 104, 92)      # secondary text
CREAM = (250, 244, 232)        # light text on dark background
CREAM_SOFT = (188, 176, 162)

# Accents
TOMATO = (228, 74, 58)         # main red
MUSTARD = (242, 188, 64)       # main yellow
MUSTARD_DEEP = (214, 158, 40)
PICKLE = (122, 168, 74)        # green
GRILL = (92, 64, 48)           # grill brown

# Moods (from happy to furious) — drive the bar/face colors
MOOD_HAPPY = (104, 188, 110)
MOOD_NEUTRAL = (240, 196, 78)
MOOD_ANNOYED = (236, 146, 56)
MOOD_ANGRY = (224, 78, 66)

# Customer skin tones (picked at random to vary the characters)
SKIN_TONES = [
    (255, 219, 178),
    (240, 195, 150),
    (210, 162, 120),
    (170, 122, 86),
    (132, 92, 64),
]
HAIR_COLORS = [
    (54, 40, 32), (90, 62, 40), (30, 28, 32),
    (180, 120, 60), (200, 200, 210), (190, 70, 70),
]
SHIRT_COLORS = [
    (90, 130, 200), (200, 100, 120), (110, 170, 130),
    (210, 160, 70), (150, 120, 190), (90, 170, 180),
]

# ---------------------------------------------------------------------------
# INGREDIENTS: base colors (the detailed drawing is in graphics.py)
# ---------------------------------------------------------------------------
INGREDIENT_COLORS = {
    "pain_bas": (224, 168, 96),
    "steak": (110, 70, 50),
    "fromage": (248, 198, 70),
    "salade": (118, 186, 86),
    "tomate": (220, 74, 64),
    "pain_haut": (232, 178, 104),
    "frites": (240, 200, 90),
    "soda": (96, 140, 220),
}

# Nice display label shown for each ingredient (instead of the technical name).
INGREDIENT_LABELS = {
    "pain_bas": "Bottom bun",
    "steak": "steak",
    "fromage": "Cheese",
    "salade": "Lettuce",
    "tomate": "Tomato",
    "pain_haut": "Top bun",
    "frites": "Fries",
    "soda": "Soda",
}

# ---------------------------------------------------------------------------
# GAMEPLAY
# ---------------------------------------------------------------------------
START_LIVES = 3
CUSTOMER_PATIENCE = 18.0
SPAWN_INTERVAL = 4.0
MAX_CUSTOMERS = 3

SCORE_PER_ORDER = 100
SCORE_TIME_BONUS = 5

# ---------------------------------------------------------------------------
# CUSTOMER LAYOUT
# ---------------------------------------------------------------------------
CUSTOMER_SLOT_Y = 96
CUSTOMER_SLOT_WIDTH = 372
CUSTOMER_SLOT_HEIGHT = 250
CUSTOMER_SLOT_SPACING = 28
CUSTOMER_MARGIN_X = 40
