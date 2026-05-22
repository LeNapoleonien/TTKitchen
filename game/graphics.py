"""
graphics.py
-----------
Reusable DRAWING toolbox. No game logic here: only functions that take a surface
and draw nice things onto it.

It contains:
  - improved primitives (rounded panels with shadow, gradients)
  - the detailed rendering of INGREDIENTS (real food, not plain dots)
  - the rendering of a CUSTOMER character (head, hair, body, expressive face)

Separating "how it's drawn" from "when/where it's drawn" keeps the rest of the
code readable: ui.py and kitchen.py call these functions without worrying about
the rendering details.
"""

import math
import pygame
from . import settings as S


# ===========================================================================
# BACKGROUND GRADIENT CACHE
# ===========================================================================
_bg_cache = None


def draw_background(surface):
    """Soft vertical gradient, drawn once then cached."""
    global _bg_cache
    size = surface.get_size()
    if _bg_cache is None or _bg_cache.get_size() != size:
        _bg_cache = pygame.Surface(size)
        w, h = size
        top, bot = S.BG_TOP, S.BG_BOTTOM
        for y in range(h):
            t = y / h
            color = (
                int(top[0] + (bot[0] - top[0]) * t),
                int(top[1] + (bot[1] - top[1]) * t),
                int(top[2] + (bot[2] - top[2]) * t),
            )
            pygame.draw.line(_bg_cache, color, (0, y), (w, y))
        # A few light spots for atmosphere (soft inverse vignette).
        _add_glow(_bg_cache, (int(w * 0.5), int(h * 0.18)), 280, (60, 54, 78), 40)
    surface.blit(_bg_cache, (0, 0))


def _add_glow(surface, center, radius, color, max_alpha):
    """Add a translucent radial glow (to give the background depth)."""
    glow = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
    for i in range(radius, 0, -2):
        a = int(max_alpha * (i / radius))
        pygame.draw.circle(glow, (*color, max_alpha - a), (radius, radius), i)
    surface.blit(glow, (center[0] - radius, center[1] - radius),
                 special_flags=pygame.BLEND_RGB_ADD)


# ===========================================================================
# PANELS & SHADOWS
# ===========================================================================
def panel(surface, rect, color, radius=16, shadow=10, edge=None, edge_w=0):
    """
    Draw a rounded panel with a soft drop shadow.
    rect   : pygame.Rect
    shadow : shadow offset/intensity (0 = no shadow)
    edge   : optional border color
    """
    rect = pygame.Rect(rect)
    if shadow > 0:
        shadow_surf = pygame.Surface((rect.width + shadow * 2,
                                      rect.height + shadow * 2), pygame.SRCALPHA)
        for i in range(shadow, 0, -1):
            a = int(60 * (1 - i / shadow))
            r = pygame.Rect(shadow - i, shadow - i + 4,
                            rect.width + i * 2, rect.height + i * 2)
            pygame.draw.rect(shadow_surf, (0, 0, 0, a), r, border_radius=radius + i)
        surface.blit(shadow_surf, (rect.x - shadow, rect.y - shadow))

    pygame.draw.rect(surface, color, rect, border_radius=radius)
    if edge and edge_w > 0:
        pygame.draw.rect(surface, edge, rect, width=edge_w, border_radius=radius)


def rounded_bar(surface, rect, ratio, color, bg_color):
    """Rounded progress bar (background + proportional fill)."""
    rect = pygame.Rect(rect)
    pygame.draw.rect(surface, bg_color, rect, border_radius=rect.height // 2)
    fill_w = int(rect.width * max(0.0, min(1.0, ratio)))
    if fill_w >= rect.height:
        fill = pygame.Rect(rect.x, rect.y, fill_w, rect.height)
        pygame.draw.rect(surface, color, fill, border_radius=rect.height // 2)
        # Light highlight at the top of the bar.
        hi = pygame.Rect(rect.x + 3, rect.y + 2, max(0, fill_w - 6), rect.height // 3)
        light = tuple(min(255, c + 40) for c in color)
        pygame.draw.rect(surface, light, hi, border_radius=rect.height // 3)


def lighten(color, amount):
    return tuple(min(255, int(c + amount)) for c in color)


def darken(color, amount):
    return tuple(max(0, int(c - amount)) for c in color)


# ===========================================================================
# INGREDIENTS — detailed food-style rendering
# ===========================================================================
# Each function draws one ingredient centered in a given rectangle.
# They are gathered in a dictionary to call the right drawing by name.

def _bun_bottom(surf, r, c):
    base = S.INGREDIENT_COLORS["pain_bas"]
    pygame.draw.ellipse(surf, darken(base, 30), (r.x, r.centery, r.w, r.h // 2))
    pygame.draw.ellipse(surf, base, (r.x, r.y + r.h * 0.25, r.w, r.h * 0.55))


def _bun_top(surf, r, c):
    base = S.INGREDIENT_COLORS["pain_haut"]
    dome = pygame.Rect(r.x, r.y + r.h * 0.2, r.w, r.h * 0.8)
    pygame.draw.ellipse(surf, darken(base, 25), dome)
    pygame.draw.ellipse(surf, base, (r.x, r.y, r.w, r.h * 0.85))
    # Sesame seeds.
    seed = lighten(base, 50)
    for sx, sy in [(0.35, 0.35), (0.55, 0.3), (0.45, 0.5), (0.65, 0.45), (0.3, 0.55)]:
        pygame.draw.ellipse(surf, seed,
                            (r.x + r.w * sx, r.y + r.h * sy, 6, 4))


def _steak(surf, r, c):
    base = S.INGREDIENT_COLORS["steak"]
    patty = pygame.Rect(r.x, r.y + r.h * 0.3, r.w, r.h * 0.4)
    pygame.draw.rect(surf, base, patty, border_radius=10)
    pygame.draw.rect(surf, lighten(base, 25), patty, width=2, border_radius=10)
    # Grill marks.
    for i in range(3):
        gx = r.x + r.w * (0.28 + i * 0.2)
        pygame.draw.line(surf, darken(base, 30),
                         (gx, patty.y + 4), (gx, patty.bottom - 4), 3)


def _cheese(surf, r, c):
    base = S.INGREDIENT_COLORS["fromage"]
    pts = [(r.x, r.y + r.h * 0.4), (r.right, r.y + r.h * 0.4),
           (r.right, r.y + r.h * 0.55), (r.centerx, r.y + r.h * 0.72),
           (r.x, r.y + r.h * 0.55)]
    pygame.draw.polygon(surf, base, pts)
    pygame.draw.polygon(surf, darken(base, 30), pts, 2)


def _lettuce(surf, r, c):
    base = S.INGREDIENT_COLORS["salade"]
    y = r.y + r.h * 0.45
    pygame.draw.rect(surf, base, (r.x, y, r.w, r.h * 0.18))
    # Wavy edge.
    for i in range(7):
        cx = r.x + r.w * (i + 0.5) / 7
        pygame.draw.circle(surf, lighten(base, 20), (int(cx), int(y)), 7)


def _tomato(surf, r, c):
    base = S.INGREDIENT_COLORS["tomate"]
    cy = r.y + r.h * 0.5
    pygame.draw.ellipse(surf, base, (r.x + 4, cy, r.w - 8, r.h * 0.3))
    pygame.draw.ellipse(surf, lighten(base, 30),
                        (r.x + 4, cy, r.w - 8, r.h * 0.3), 2)


def _fries(surf, r, c):
    box = S.TOMATO
    bx = pygame.Rect(r.centerx - r.w * 0.28, r.y + r.h * 0.45, r.w * 0.56, r.h * 0.5)
    # Fries sticking out.
    fry = S.INGREDIENT_COLORS["frites"]
    for i in range(5):
        fx = bx.x + 6 + i * (bx.w - 10) / 4
        fh = r.h * (0.4 + 0.12 * (i % 2))
        pygame.draw.rect(surf, fry, (fx, bx.y - fh + 8, 7, fh), border_radius=2)
        pygame.draw.rect(surf, darken(fry, 25), (fx, bx.y - fh + 8, 7, fh), 1, border_radius=2)
    pygame.draw.rect(surf, box, bx, border_radius=4)
    pygame.draw.rect(surf, darken(box, 30), bx, 2, border_radius=4)


def _soda(surf, r, c):
    cup = (236, 236, 240)
    cr = pygame.Rect(r.centerx - r.w * 0.22, r.y + r.h * 0.32, r.w * 0.44, r.h * 0.55)
    pygame.draw.rect(surf, cup, cr, border_radius=6)
    pygame.draw.rect(surf, S.TOMATO, (cr.x, cr.y + cr.h * 0.3, cr.w, cr.h * 0.25))
    # Straw.
    pygame.draw.line(surf, S.MUSTARD, (cr.centerx + 6, cr.y - 12),
                     (cr.centerx - 2, cr.y + 6), 4)


INGREDIENT_DRAWERS = {
    "pain_bas": _bun_bottom,
    "pain_haut": _bun_top,
    "steak": _steak,
    "fromage": _cheese,
    "salade": _lettuce,
    "tomate": _tomato,
    "frites": _fries,
    "soda": _soda,
}


def draw_ingredient(surface, name, rect):
    """Draw the named ingredient, centered in rect."""
    drawer = INGREDIENT_DRAWERS.get(name)
    color = S.INGREDIENT_COLORS.get(name, S.CREAM_SOFT)
    if drawer:
        drawer(surface, pygame.Rect(rect), color)
    else:
        pygame.draw.circle(surface, color, pygame.Rect(rect).center, 12)


def draw_burger_icon(surface, ingredients, rect):
    """
    Draw a small burger-style stack from a list of ingredients: each ingredient
    becomes a layer stacked from bottom to top.
    Used for the customer's order icon.
    """
    rect = pygame.Rect(rect)
    n = max(1, len(ingredients))
    layer_h = rect.h / n
    for i, ing in enumerate(reversed(ingredients)):
        ly = rect.y + i * layer_h
        cell = pygame.Rect(rect.x, int(ly), rect.w, int(layer_h) + 6)
        draw_ingredient(surface, ing, cell)


# ===========================================================================
# CUSTOMER CHARACTER
# ===========================================================================
def draw_customer_character(surface, center, scale, look, mood_ratio, leaving=None):
    """
    Draw a small expressive character.
    center     : (x, y) of the head center
    scale      : size factor (1.0 = normal)
    look       : dict {skin, hair, shirt} colors chosen for this customer
    mood_ratio : 0..1 of patience -> drives the expression
    leaving    : None, "happy" or "angry" to force the leaving expression
    """
    cx, cy = int(center[0]), int(center[1])
    head_r = int(40 * scale)

    skin = look["skin"]
    hair = look["hair"]
    shirt = look["shirt"]

    # Body (shoulders) peeking below the head.
    body_rect = pygame.Rect(cx - int(46 * scale), cy + int(20 * scale),
                            int(92 * scale), int(70 * scale))
    pygame.draw.ellipse(surface, shirt, body_rect)
    pygame.draw.ellipse(surface, darken(shirt, 25), body_rect, 2)

    # Head.
    pygame.draw.circle(surface, skin, (cx, cy), head_r)
    pygame.draw.circle(surface, darken(skin, 25), (cx, cy), head_r, 2)
    # Ears.
    pygame.draw.circle(surface, skin, (cx - head_r, cy + 4), int(8 * scale))
    pygame.draw.circle(surface, skin, (cx + head_r, cy + 4), int(8 * scale))

    # Hair (cap).
    hair_rect = pygame.Rect(cx - head_r - 2, cy - head_r - 8,
                            head_r * 2 + 4, head_r + 12)
    pygame.draw.ellipse(surface, hair, hair_rect)
    # Cut-out to reveal the face.
    pygame.draw.ellipse(surface, skin,
                        (cx - head_r + 4, cy - head_r // 2,
                         head_r * 2 - 8, head_r + 6))

    # Determine the expression.
    if leaving == "happy":
        expr = "happy"
    elif leaving == "angry":
        expr = "angry"
    elif mood_ratio > 0.6:
        expr = "happy"
    elif mood_ratio > 0.3:
        expr = "neutral"
    elif mood_ratio > 0.0:
        expr = "annoyed"
    else:
        expr = "angry"

    _draw_face(surface, (cx, cy), head_r, expr, scale)


def _draw_face(surface, center, head_r, expr, scale):
    cx, cy = center
    eye_y = cy - int(4 * scale)
    eye_dx = int(15 * scale)
    eye_r = max(2, int(4 * scale))
    ink = (40, 32, 30)

    # Eyebrows depending on mood.
    if expr in ("annoyed", "angry"):
        # Furrowed brows (aggressive diagonal).
        pygame.draw.line(surface, ink, (cx - eye_dx - 6, eye_y - 12),
                         (cx - eye_dx + 6, eye_y - 6), 3)
        pygame.draw.line(surface, ink, (cx + eye_dx - 6, eye_y - 6),
                         (cx + eye_dx + 6, eye_y - 12), 3)
    elif expr == "neutral":
        pygame.draw.line(surface, ink, (cx - eye_dx - 5, eye_y - 9),
                         (cx - eye_dx + 5, eye_y - 9), 2)
        pygame.draw.line(surface, ink, (cx + eye_dx - 5, eye_y - 9),
                         (cx + eye_dx + 5, eye_y - 9), 2)

    # Eyes.
    pygame.draw.circle(surface, ink, (cx - eye_dx, eye_y), eye_r)
    pygame.draw.circle(surface, ink, (cx + eye_dx, eye_y), eye_r)

    # Red cheeks if furious.
    if expr == "angry":
        blush = (228, 120, 110)
        pygame.draw.circle(surface, blush, (cx - eye_dx - 4, cy + int(8 * scale)), int(6 * scale))
        pygame.draw.circle(surface, blush, (cx + eye_dx + 4, cy + int(8 * scale)), int(6 * scale))

    # Mouth.
    my = cy + int(18 * scale)
    mw = int(20 * scale)
    if expr == "happy":
        pygame.draw.arc(surface, ink, (cx - mw, my - 10, mw * 2, 22), 3.5, 6.0, 3)
    elif expr == "neutral":
        pygame.draw.line(surface, ink, (cx - mw // 2, my), (cx + mw // 2, my), 3)
    elif expr == "annoyed":
        pygame.draw.line(surface, ink, (cx - mw // 2, my + 2), (cx + mw // 2, my - 2), 3)
    else:  # angry
        pygame.draw.arc(surface, ink, (cx - mw, my, mw * 2, 20), 0.4, 2.7, 3)


# ===========================================================================
# TEXT EFFECTS
# ===========================================================================
def draw_text_with_shadow(surface, font, text, color, pos, shadow=(0, 0, 0), off=2, center=False):
    sh = font.render(text, True, shadow)
    tx = font.render(text, True, color)
    if center:
        rect = tx.get_rect(center=pos)
        surface.blit(sh, (rect.x + off, rect.y + off))
        surface.blit(tx, rect)
    else:
        surface.blit(sh, (pos[0] + off, pos[1] + off))
        surface.blit(tx, pos)
