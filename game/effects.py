"""
effects.py
----------
Small ephemeral visual effects: the "score popups" (e.g. "+150" floating up and
fading out) and a screen color flash.

These are short-lived objects: we create them, they animate for a few tenths of
a second, then remove themselves. The GameManager keeps a list of these effects,
updates them and draws them.
"""

import pygame
from . import settings as S


class ScorePopup:
    """A piece of text that appears, drifts up slowly and fades out."""

    def __init__(self, x, y, text, color):
        self.x = x
        self.y = y
        self.text = text
        self.color = color
        self.life = 1.1          # lifetime in seconds
        self.age = 0.0

    @property
    def dead(self):
        return self.age >= self.life

    def update(self, dt):
        self.age += dt
        self.y -= 38 * dt        # drift up

    def draw(self, surface, font):
        t = self.age / self.life
        alpha = int(255 * (1 - t))
        # Render the text on a separate surface to handle transparency.
        label = font.render(self.text, True, self.color)
        label.set_alpha(alpha)
        rect = label.get_rect(center=(int(self.x), int(self.y)))
        # Shadow.
        shadow = font.render(self.text, True, (0, 0, 0))
        shadow.set_alpha(int(alpha * 0.4))
        surface.blit(shadow, (rect.x + 2, rect.y + 2))
        surface.blit(label, rect)


class Flash:
    """A color veil covering the screen and fading out (success/error)."""

    def __init__(self, color, strength=70):
        self.color = color
        self.strength = strength
        self.life = 0.35
        self.age = 0.0

    @property
    def dead(self):
        return self.age >= self.life

    def update(self, dt):
        self.age += dt

    def draw(self, surface):
        t = self.age / self.life
        alpha = int(self.strength * (1 - t))
        if alpha <= 0:
            return
        veil = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        veil.fill((*self.color, alpha))
        surface.blit(veil, (0, 0))
