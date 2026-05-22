"""
game_manager.py
---------------
The orchestrator. It doesn't do the work itself: it coordinates.

Responsibilities:
  - hold the global game state (MENU / PLAYING / GAME_OVER)
  - manage score, lives, and global time (for animations)
  - spawn customers and manage effects (popups, flash)
  - dispatch events and updates, then draw everything

Pattern: a screen state machine. Only one screen active at a time.

IMPORTANT (fullscreen): the mouse position is passed in by main.py ALREADY
converted to LOGICAL coordinates (those of the game surface). So the
GameManager never calls pygame.mouse.get_pos() itself.
"""

import math
import pygame
from . import settings as S
from .customer import Customer, LEAVING_ANGRY, LEAVING_HAPPY, WAITING
from .kitchen import Kitchen
from . import ui
from . import graphics as G
from .effects import ScorePopup, Flash

MENU = "menu"
PLAYING = "playing"
GAME_OVER = "game_over"


def _load_fonts():
    """Load a set of fonts. We try a rounded/cartoon-looking font, falling back
    to a generic one if unavailable (robust everywhere)."""
    def make(size, bold=False):
        # SysFont with a preference list: pygame picks the first available one.
        return pygame.font.SysFont("comicsansms,arialroundedmtbold,verdana,arial",
                                   size, bold=bold)
    return {
        "title": make(30, bold=True),
        "big": make(34, bold=True),
        "card_title": make(22, bold=True),
        "btn": make(24, bold=True),
        "small": make(17),
        "huge": make(64, bold=True),
    }


class GameManager:
    def __init__(self):
        self.fonts = _load_fonts()
        self.time = 0.0           # global time for cyclic animations
        self.state = MENU
        self.mouse = (0, 0)
        self.reset()

    def reset(self):
        self.score = 0
        self.lives = S.START_LIVES
        self.customers = []
        self.kitchen = Kitchen()
        self.spawn_timer = 1.0
        self.popups = []          # list of ScorePopup
        self.flashes = []         # list of Flash

    # =======================================================================
    # EVENTS
    # =======================================================================
    def handle_event(self, event, mouse_logical):
        self.mouse = mouse_logical
        if self.state == MENU:
            if event.type in (pygame.MOUSEBUTTONDOWN, pygame.KEYDOWN):
                self.reset()
                self.state = PLAYING

        elif self.state == PLAYING:
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                action = self.kitchen.handle_click(mouse_logical)
                if action == "serve":
                    self._try_serve()

        elif self.state == GAME_OVER:
            if event.type in (pygame.MOUSEBUTTONDOWN, pygame.KEYDOWN):
                self.state = MENU

    def _try_serve(self):
        plate = self.kitchen.take_plate()
        if not plate:
            return
        for cust in self.customers:
            success, points = cust.serve(plate)
            if success:
                self.score += points
                # Success effects: points popup + green flash.
                cx = cust.rect.centerx
                cy = cust.rect.y + 40
                self.popups.append(ScorePopup(cx, cy, f"+{points}", S.MUSTARD))
                self.flashes.append(Flash(S.PICKLE, strength=45))
                return
        # No match: light red flash (the plate is wasted).
        self.flashes.append(Flash(S.TOMATO, strength=35))

    # =======================================================================
    # UPDATE
    # =======================================================================
    def update(self, dt, mouse_logical):
        self.time += dt
        self.mouse = mouse_logical

        # Effects: update them and remove the dead ones.
        for p in self.popups:
            p.update(dt)
        for f in self.flashes:
            f.update(dt)
        self.popups = [p for p in self.popups if not p.dead]
        self.flashes = [f for f in self.flashes if not f.dead]

        if self.state != PLAYING:
            return

        self.kitchen.update(dt)
        self._update_spawn(dt)
        for cust in self.customers:
            cust.update(dt)
        self._cleanup_customers()

        if self.lives <= 0:
            self.state = GAME_OVER

    def _update_spawn(self, dt):
        if len(self.customers) >= S.MAX_CUSTOMERS:
            return
        self.spawn_timer -= dt
        if self.spawn_timer <= 0:
            slot = self._find_free_slot()
            if slot is not None:
                self.customers.append(Customer(slot))
            self.spawn_timer = S.SPAWN_INTERVAL

    def _find_free_slot(self):
        occupied = {c.slot_index for c in self.customers}
        for i in range(S.MAX_CUSTOMERS):
            if i not in occupied:
                return i
        return None

    def _cleanup_customers(self):
        remaining = []
        for cust in self.customers:
            if cust.is_done:
                if cust.state == LEAVING_ANGRY:
                    self.lives -= 1
            else:
                remaining.append(cust)
        self.customers = remaining

    # =======================================================================
    # DRAWING
    # =======================================================================
    def draw(self, surface):
        G.draw_background(surface)
        if self.state == MENU:
            self._draw_menu(surface)
        elif self.state == PLAYING:
            self._draw_playing(surface)
        elif self.state == GAME_OVER:
            self._draw_game_over(surface)
        # Flashes cover the whole screen, drawn last.
        for f in self.flashes:
            f.draw(surface)

    def _draw_playing(self, surface):
        for cust in self.customers:
            ui.draw_customer(surface, self.fonts, cust, self.time)
        self.kitchen.draw(surface, self.fonts, self.mouse)
        ui.draw_hud(surface, self.fonts, self.score, self.lives)
        for p in self.popups:
            p.draw(surface, self.fonts["big"])

    def _draw_menu(self, surface):
        # Big sign-style title.
        cx = S.GAME_W // 2
        wob = math.sin(self.time * 2) * 4
        ui.draw_centered_text(surface, self.fonts["huge"], "T&T",
                              S.MUSTARD, 200 + wob)
        ui.draw_centered_text(surface, self.fonts["huge"], "KITCHEN",
                              S.TOMATO, 270 + wob)

        # A decorative customer waving hello.
        look = {"skin": S.SKIN_TONES[0], "hair": S.HAIR_COLORS[1], "shirt": S.SHIRT_COLORS[0]}
        G.draw_customer_character(surface, (cx, 390 + math.sin(self.time * 3) * 6),
                                  1.5, look, 1.0)

        ui.draw_centered_text(surface, self.fonts["card_title"],
                              "Serve your customers before they lose patience!",
                              S.CREAM, 540)
        # Pulsing "press to play" button.
        pulse = 1 + math.sin(self.time * 4) * 0.04
        bw, bh = int(320 * pulse), int(60 * pulse)
        btn = pygame.Rect(0, 0, bw, bh)
        btn.center = (cx, 610)
        G.panel(surface, btn, S.PICKLE, radius=30, shadow=10, edge=G.darken(S.PICKLE, 40), edge_w=3)
        ui.draw_centered_text(surface, self.fonts["btn"], "PLAY",
                              S.CREAM, 610, shadow=True)
        ui.draw_centered_text(surface, self.fonts["small"],
                              "F: fullscreen     Esc: exit fullscreen",
                              S.CREAM_SOFT, 670, shadow=False)

    def _draw_game_over(self, surface):
        veil = pygame.Surface((S.GAME_W, S.GAME_H), pygame.SRCALPHA)
        veil.fill((0, 0, 0, 150))
        surface.blit(veil, (0, 0))

        ui.draw_centered_text(surface, self.fonts["huge"], "GAME OVER",
                              S.TOMATO, 240)
        ui.draw_centered_text(surface, self.fonts["big"],
                              f"Final score: {self.score}", S.MUSTARD, 340)
        pulse = 0.5 + 0.5 * math.sin(self.time * 4)
        col = tuple(int(S.CREAM_SOFT[i] + (S.CREAM[i] - S.CREAM_SOFT[i]) * pulse) for i in range(3))
        ui.draw_centered_text(surface, self.fonts["card_title"],
                              "Click or press any key to play again",
                              col, 430)
