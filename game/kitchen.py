"""
kitchen.py
----------
The kitchen: the bottom strip where the player assembles a plate.

Responsibilities:
  - show the ingredient buttons (with a drawing of the food on each)
  - hold the current "plate" (the stack of added ingredients)
  - handle the SERVE and CLEAR buttons

The kitchen does NOT judge whether a plate is correct: it just builds the list.
The GameManager compares it against the customers.
"""

import math
import pygame
from . import settings as S
from . import recipes
from . import graphics as G


class Button:
    """Reusable rounded button, with hover and an optional food drawing."""

    def __init__(self, rect, label, color, ingredient=None):
        self.rect = pygame.Rect(rect)
        self.label = label
        self.color = color
        self.ingredient = ingredient   # name of food to draw, or None
        self._press = 0.0              # tiny press-down animation

    def is_hovered(self, mouse):
        return self.rect.collidepoint(mouse)

    def press(self):
        self._press = 1.0

    def update(self, dt):
        if self._press > 0:
            self._press = max(0.0, self._press - dt * 5)

    def draw(self, surface, font, mouse):
        hovered = self.is_hovered(mouse)
        r = self.rect.copy()
        # Press: the key sinks a little when clicked.
        push = int(self._press * 4)
        r.move_ip(0, push)

        color = G.lighten(self.color, 22) if hovered else self.color
        G.panel(surface, r, color, radius=14, shadow=max(2, 8 - push),
                edge=G.darken(self.color, 35), edge_w=2)

        if self.ingredient:
            # Draw the food in the top half of the button.
            food_rect = pygame.Rect(r.x, r.y + 2, r.w, r.h - 24)
            G.draw_ingredient(surface, self.ingredient, food_rect)
            # Label on a small dark ribbon at the bottom for readability.
            ribbon = pygame.Rect(r.x + 6, r.bottom - 22, r.w - 12, 17)
            ribbon_col = G.darken(self.color, 60)
            pygame.draw.rect(surface, ribbon_col, ribbon, border_radius=8)
            txt = font.render(self.label, True, S.CREAM)
            surface.blit(txt, txt.get_rect(center=ribbon.center))
        else:
            txt = font.render(self.label, True, (255, 255, 255))
            sh = font.render(self.label, True, (0, 0, 0))
            surface.blit(sh, sh.get_rect(center=(r.centerx + 1, r.centery + 1)))
            surface.blit(txt, txt.get_rect(center=r.center))


class Kitchen:
    PANEL_H = 250

    def __init__(self):
        self.plate = []
        self.ingredient_buttons = []
        self._build_ingredient_buttons()

        self.serve_button = Button(
            (S.GAME_W - 220, S.GAME_H - 72, 188, 54), "SERVE", S.PICKLE)
        self.clear_button = Button(
            (S.GAME_W - 424, S.GAME_H - 72, 188, 54), "CLEAR", S.TOMATO)

    def _build_ingredient_buttons(self):
        per_row = 4
        bw, bh = 150, 86
        gap_x, gap_y = 16, 16
        start_x = 36
        start_y = S.GAME_H - self.PANEL_H + 30

        for i, name in enumerate(recipes.ALL_INGREDIENTS):
            row, col = divmod(i, per_row)
            x = start_x + col * (bw + gap_x)
            y = start_y + row * (bh + gap_y)
            color = S.INGREDIENT_COLORS.get(name, S.CREAM_SOFT)
            label = S.INGREDIENT_LABELS.get(name, name)
            self.ingredient_buttons.append(Button((x, y, bw, bh), label, color, ingredient=name))

    # -----------------------------------------------------------------------
    def update(self, dt):
        for b in self.ingredient_buttons:
            b.update(dt)
        self.serve_button.update(dt)
        self.clear_button.update(dt)

    def handle_click(self, mouse):
        for b in self.ingredient_buttons:
            if b.is_hovered(mouse):
                b.press()
                self.plate.append(b.ingredient)
                return None
        if self.clear_button.is_hovered(mouse):
            self.clear_button.press()
            self.plate.clear()
            return None
        if self.serve_button.is_hovered(mouse):
            self.serve_button.press()
            return "serve"
        return None

    def take_plate(self):
        plate = list(self.plate)
        self.plate.clear()
        return plate

    # -----------------------------------------------------------------------
    def draw(self, surface, fonts, mouse):
        panel_top = S.GAME_H - self.PANEL_H

        # Wooden counter (the work surface).
        counter = pygame.Rect(0, panel_top, S.GAME_W, self.PANEL_H)
        pygame.draw.rect(surface, S.PANEL, counter)
        pygame.draw.rect(surface, S.COUNTER_TOP, (0, panel_top, S.GAME_W, 6))
        pygame.draw.rect(surface, S.MUSTARD, (0, panel_top - 3, S.GAME_W, 3))

        # Section title.
        lbl = fonts["card_title"].render("KITCHEN", True, S.CREAM_SOFT)
        surface.blit(lbl, (36, panel_top + 4))

        for b in self.ingredient_buttons:
            b.draw(surface, fonts["small"], mouse)

        self._draw_tray(surface, fonts)
        self.serve_button.draw(surface, fonts["btn"], mouse)
        self.clear_button.draw(surface, fonts["btn"], mouse)

    def _draw_tray(self, surface, fonts):
        """The tray where the current plate is stacked."""
        panel_top = S.GAME_H - self.PANEL_H
        tray = pygame.Rect(S.GAME_W - 424, panel_top + 30, 388, 134)
        G.panel(surface, tray, S.PANEL_LIGHT, radius=16, shadow=6,
                edge=G.darken(S.PANEL_LIGHT, 22), edge_w=2)

        # Header row with a divider.
        title = fonts["card_title"].render("Tray", True, S.CREAM)
        surface.blit(title, (tray.x + 16, tray.y + 8))
        count = fonts["small"].render(f"{len(self.plate)} items", True, S.CREAM_SOFT)
        surface.blit(count, count.get_rect(midright=(tray.right - 16, tray.y + 18)))
        pygame.draw.line(surface, G.darken(S.PANEL_LIGHT, 24),
                         (tray.x + 14, tray.y + 36), (tray.right - 14, tray.y + 36), 2)

        # Empty state.
        if not self.plate:
            hint = fonts["small"].render("Tap ingredients to build a plate",
                                         True, G.darken(S.CREAM_SOFT, 30))
            surface.blit(hint, hint.get_rect(center=(tray.centerx, tray.y + 86)))
            return

        # Framed icon slot on the left (mirrors the order card).
        slot = pygame.Rect(tray.x + 14, tray.y + 46, 46, 76)
        G.panel(surface, slot, G.darken(S.PANEL_LIGHT, 12), radius=10, shadow=0,
                edge=G.darken(S.PANEL_LIGHT, 28), edge_w=2)
        G.draw_burger_icon(surface, self.plate, slot.inflate(-10, -10))

        # Ingredient list, two columns so long plates stay tidy.
        items = self.plate
        col_starts = [tray.x + 74, tray.x + 232]
        per_col = 3
        for idx, ing in enumerate(items[:6]):
            col_i = idx // per_col
            row_i = idx % per_col
            x = col_starts[col_i]
            y = tray.y + 48 + row_i * 24
            colr = S.INGREDIENT_COLORS.get(ing, S.CREAM_SOFT)
            pygame.draw.circle(surface, colr, (x + 6, y + 8), 6)
            pygame.draw.circle(surface, G.darken(colr, 40), (x + 6, y + 8), 6, 1)
            label = S.INGREDIENT_LABELS.get(ing, ing)
            txt = fonts["small"].render(label, True, S.CREAM)
            surface.blit(txt, (x + 18, y))
        if len(items) > 6:
            more = fonts["small"].render(f"+{len(items) - 6} more", True, S.CREAM_SOFT)
            surface.blit(more, (col_starts[1], tray.y + 48 + per_col * 24))
