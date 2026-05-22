"""
customer.py
-----------
The customer: the heart of the game.

Each customer is a SMALL STATE MACHINE. It moves through successive steps and
can only be in one state at a time:

   ARRIVING --> WAITING --> LEAVING_HAPPY  (served in time)
                         -> LEAVING_ANGRY  (patience ran out)

During WAITING, patience drains in real seconds (thanks to dt).
Its MOOD is NOT stored: it is COMPUTED from the remaining patience percentage.
A single source of truth (patience), everything else follows from it.
"""

import random
import pygame
from . import settings as S
from .order import Order

# Possible states (plain strings, readable and good enough here).
ARRIVING = "arriving"
WAITING = "waiting"
LEAVING_HAPPY = "leaving_happy"
LEAVING_ANGRY = "leaving_angry"

ARRIVE_TIME = 0.45     # duration of the arrival animation (s)
LEAVE_TIME = 0.55      # duration of the leave animation (s)


class Customer:
    def __init__(self, slot_index):
        self.slot_index = slot_index
        self.order = Order(ordered_matters=True)

        self.max_patience = S.CUSTOMER_PATIENCE
        self.patience = S.CUSTOMER_PATIENCE

        self.state = ARRIVING
        self.anim_timer = 0.0       # counts up during ARRIVING, down during LEAVING

        # Shake effect when served the wrong plate.
        self.shake = 0.0

        # Random appearance: every customer is unique.
        self.look = {
            "skin": random.choice(S.SKIN_TONES),
            "hair": random.choice(S.HAIR_COLORS),
            "shirt": random.choice(S.SHIRT_COLORS),
        }
        # Small phase offset so customers don't all "breathe" in sync.
        self.bob_phase = random.uniform(0, 6.28)

        # Panel rectangle (layout computed once).
        x = S.CUSTOMER_MARGIN_X + (S.CUSTOMER_SLOT_WIDTH + S.CUSTOMER_SLOT_SPACING) * slot_index
        self.rect = pygame.Rect(x, S.CUSTOMER_SLOT_Y,
                                S.CUSTOMER_SLOT_WIDTH, S.CUSTOMER_SLOT_HEIGHT)

    # -----------------------------------------------------------------------
    # COMPUTED PROPERTIES
    # -----------------------------------------------------------------------
    @property
    def patience_ratio(self):
        return max(0.0, self.patience / self.max_patience)

    @property
    def mood_color(self):
        r = self.patience_ratio
        if r > 0.6:
            return S.MOOD_HAPPY
        elif r > 0.3:
            return S.MOOD_NEUTRAL
        elif r > 0.0:
            return S.MOOD_ANNOYED
        else:
            return S.MOOD_ANGRY

    @property
    def appear_progress(self):
        """0..1: progress of the arrival animation (for the slide-in)."""
        return min(1.0, self.anim_timer / ARRIVE_TIME)

    @property
    def leave_progress(self):
        """0..1: progress of the leave animation."""
        if self.state in (LEAVING_HAPPY, LEAVING_ANGRY):
            return 1.0 - max(0.0, self.anim_timer / LEAVE_TIME)
        return 0.0

    @property
    def is_done(self):
        return self.state in (LEAVING_HAPPY, LEAVING_ANGRY) and self.anim_timer <= 0

    @property
    def leaving_kind(self):
        if self.state == LEAVING_HAPPY:
            return "happy"
        if self.state == LEAVING_ANGRY:
            return "angry"
        return None

    # -----------------------------------------------------------------------
    # UPDATE
    # -----------------------------------------------------------------------
    def update(self, dt):
        if self.shake > 0:
            self.shake = max(0.0, self.shake - dt * 4)

        if self.state == ARRIVING:
            self.anim_timer += dt
            if self.anim_timer >= ARRIVE_TIME:
                self.state = WAITING
                self.anim_timer = 0.0

        elif self.state == WAITING:
            self.patience -= dt
            if self.patience <= 0:
                self.patience = 0
                self.leave(happy=False)

        elif self.state in (LEAVING_HAPPY, LEAVING_ANGRY):
            self.anim_timer -= dt

    # -----------------------------------------------------------------------
    # ACTIONS
    # -----------------------------------------------------------------------
    def serve(self, plate):
        """Try to serve the plate. Returns (success: bool, points: int)."""
        if self.state != WAITING:
            return (False, 0)

        if self.order.matches(plate):
            bonus = int(self.patience) * S.SCORE_TIME_BONUS
            points = S.SCORE_PER_ORDER + bonus
            self.leave(happy=True)
            return (True, points)
        else:
            self.shake = 1.0   # trigger a small unhappy shake
            return (False, 0)

    def leave(self, happy):
        self.state = LEAVING_HAPPY if happy else LEAVING_ANGRY
        self.anim_timer = LEAVE_TIME
