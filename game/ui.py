"""
ui.py
-----
Informational rendering: the HUD (score, lives) and the polished customer cards
(character + illustrated order + patience bar).

Rule: these functions READ state and DRAW. They never modify anything. Drawing
must never change game logic.
"""

import math
import pygame
from . import settings as S
from . import graphics as G
from . import customer as C


# ===========================================================================
# HUD (top bar)
# ===========================================================================
def draw_hud(surface, fonts, score, lives):
    # Translucent top bar.
    bar = pygame.Surface((S.GAME_W, 72), pygame.SRCALPHA)
    bar.fill((0, 0, 0, 70))
    surface.blit(bar, (0, 0))

    # Logo / wordmark on the left, sign-style.
    G.draw_text_with_shadow(surface, fonts["title"], "T&T",
                            S.MUSTARD, (28, 14), shadow=(0, 0, 0), off=2)
    G.draw_text_with_shadow(surface, fonts["title"], "KITCHEN",
                            S.TOMATO, (28 + fonts["title"].size("T&T ")[0], 14),
                            shadow=(0, 0, 0), off=2)

    # Score in the center.
    G.draw_text_with_shadow(surface, fonts["big"], f"{score}",
                            S.CREAM, (S.GAME_W // 2, 30), center=True)
    sc_label = fonts["small"].render("SCORE", True, S.CREAM_SOFT)
    surface.blit(sc_label, sc_label.get_rect(center=(S.GAME_W // 2, 58)))

    # Lives on the right (small stylized burgers).
    base_x = S.GAME_W - 40
    for i in range(S.START_LIVES):
        x = base_x - i * 46
        active = i < lives
        _draw_life_icon(surface, (x, 36), active)


def _draw_life_icon(surface, center, active):
    cx, cy = center
    col_bun = S.MUSTARD if active else (90, 84, 96)
    col_patty = S.GRILL if active else (70, 64, 76)
    pygame.draw.ellipse(surface, col_bun, (cx - 16, cy - 14, 32, 14))
    pygame.draw.rect(surface, col_patty, (cx - 16, cy - 2, 32, 7))
    pygame.draw.ellipse(surface, G.darken(col_bun, 20), (cx - 16, cy + 3, 32, 11))


# ===========================================================================
# CUSTOMER CARD
# ===========================================================================
def draw_customer(surface, fonts, cust, t):
    """
    Draw a customer's card.
    t : global time (s) for cyclic animations (the breathing "bob").
    """
    rect = cust.rect.copy()

    # --- Animated vertical offset (arrive / leave) with easing ---
    offset_y = 0
    if cust.state == C.ARRIVING:
        p = cust.appear_progress
        ease = 1 - (1 - p) * (1 - p)            # ease-out quad
        offset_y = int(-90 * (1 - ease))
    elif cust.state in (C.LEAVING_HAPPY, C.LEAVING_ANGRY):
        p = cust.leave_progress
        ease = p * p                            # ease-in quad
        offset_y = int(-110 * ease)

    # --- Horizontal shake on a wrong plate ---
    shake_x = 0
    if cust.shake > 0:
        shake_x = int(math.sin(cust.shake * 40) * 8 * cust.shake)

    rect.move_ip(shake_x, offset_y)

    # Fade out while leaving.
    alpha = 255
    if cust.state in (C.LEAVING_HAPPY, C.LEAVING_ANGRY):
        alpha = int(255 * (1 - cust.leave_progress))

    # Draw on a temp surface to handle a global alpha cleanly.
    card = pygame.Surface((rect.w + 40, rect.h + 50), pygame.SRCALPHA)
    _draw_card_contents(card, fonts, cust, t, local_origin=(20, 20))
    card.set_alpha(alpha)
    surface.blit(card, (rect.x - 20, rect.y - 20))


def _draw_card_contents(card, fonts, cust, t, local_origin):
    """Draw the card body onto 'card' (local coords)."""
    ox, oy = local_origin
    inner = pygame.Rect(ox, oy, S.CUSTOMER_SLOT_WIDTH, S.CUSTOMER_SLOT_HEIGHT)

    # Cream panel with shadow + edge.
    G.panel(card, inner, S.CARD, radius=22, shadow=14,
            edge=S.CARD_EDGE, edge_w=3)

    # Colored strip on top of the card (mood color).
    head = pygame.Rect(inner.x, inner.y, inner.w, 8)
    pygame.draw.rect(card, cust.mood_color, head,
                     border_top_left_radius=22, border_top_right_radius=22)

    # --- Character on the left, "breathing" (bob) ---
    bob = math.sin(t * 2.4 + cust.bob_phase) * 3
    char_center = (inner.x + 74, inner.y + 100 + bob)
    G.draw_customer_character(card, char_center, 1.0, cust.look,
                              cust.patience_ratio, cust.leaving_kind)

    # --- Order panel on the right ---
    _draw_order_panel(card, fonts, cust, inner)

    # --- Patience bar at the bottom ---
    if cust.state == C.WAITING:
        bar = pygame.Rect(inner.x + 22, inner.bottom - 36, inner.w - 44, 16)
        G.rounded_bar(card, bar, cust.patience_ratio, cust.mood_color, (224, 214, 198))
        secs = int(cust.patience) + 1
        clock = fonts["small"].render(f"{secs}s", True, S.INK_SOFT)
        card.blit(clock, clock.get_rect(midright=(bar.right, bar.y - 11)))


def _draw_order_panel(card, fonts, cust, inner):
    """
    Clean order panel: a framed burger-icon slot on the left and a tidy,
    evenly-spaced ingredient list on the right. The whole panel auto-sizes
    to the number of ingredients so nothing ever feels cramped.
    """
    ingredients = cust.order.required
    n = len(ingredients)

    panel_x = inner.x + 146
    panel_y = inner.y + 22
    panel_w = inner.w - 168
    # Header (28) + one row per ingredient (22) + padding.
    panel_h = 40 + n * 22 + 8
    panel_h = min(panel_h, inner.height - 80)
    bubble = pygame.Rect(panel_x, panel_y, panel_w, panel_h)
    G.panel(card, bubble, (255, 255, 255), radius=16, shadow=6,
            edge=S.CARD_EDGE, edge_w=2)

    # Recipe title with a subtle divider underneath.
    name = fonts["card_title"].render(cust.order.recipe_name, True, S.INK)
    card.blit(name, (bubble.x + 16, bubble.y + 9))
    pygame.draw.line(card, S.CARD_EDGE,
                     (bubble.x + 14, bubble.y + 38),
                     (bubble.right - 14, bubble.y + 38), 2)

    # Left slot: framed mini burger icon.
    slot = pygame.Rect(bubble.x + 14, bubble.y + 46, 46, panel_h - 58)
    G.panel(card, slot, (248, 244, 236), radius=10, shadow=0,
            edge=S.CARD_EDGE, edge_w=2)
    icon = slot.inflate(-10, -10)
    G.draw_burger_icon(card, ingredients, icon)

    # Right column: ingredient rows, evenly spaced.
    list_x = bubble.x + 74
    row_y = bubble.y + 48
    for ing in ingredients:
        col = S.INGREDIENT_COLORS.get(ing, S.INK_SOFT)
        # Color dot.
        pygame.draw.circle(card, col, (list_x + 7, row_y + 9), 6)
        pygame.draw.circle(card, G.darken(col, 40), (list_x + 7, row_y + 9), 6, 1)
        # Label.
        label = S.INGREDIENT_LABELS.get(ing, ing)
        txt = fonts["small"].render(label, True, S.INK)
        card.blit(txt, (list_x + 20, row_y))
        row_y += 22


def draw_centered_text(surface, font, text, color, y, shadow=True):
    if shadow:
        G.draw_text_with_shadow(surface, font, text, color,
                                (S.GAME_W // 2, y), center=True)
    else:
        rendered = font.render(text, True, color)
        surface.blit(rendered, rendered.get_rect(center=(S.GAME_W // 2, y)))
