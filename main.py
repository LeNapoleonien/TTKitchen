"""
main.py
-------
Game entry point: `python main.py`.

Contains THE GAME LOOP (INPUT -> UPDATE -> DRAW, ~60 times/second) and the
FULLSCREEN handling.

FULLSCREEN TECHNIQUE (important to understand)
----------------------------------------------
1. We draw EVERYTHING onto a fixed-size "game_surface" (GAME_W x GAME_H). All
   layout is computed at this known size.
2. We SCALE that surface up to fill the real window, keeping the aspect ratio
   (letterbox: black bars if the ratio differs).
3. The mouse, however, is in SCREEN coordinates. We convert it back to LOGICAL
   coordinates (those of game_surface) before handing it to the game, otherwise
   clicks would be offset in fullscreen.
"""

import pygame
from game.settings import GAME_W, GAME_H, FPS, TITLE, WINDOWED_SIZE, START_FULLSCREEN
from game.game_manager import GameManager


def compute_scale(window_size):
    """
    Work out how to place the game surface (GAME_W x GAME_H) inside the window.
    Returns (scale, offset_x, offset_y): scale factor and margins to center
    (letterbox). The original aspect ratio is preserved.
    """
    win_w, win_h = window_size
    scale = min(win_w / GAME_W, win_h / GAME_H)
    draw_w, draw_h = int(GAME_W * scale), int(GAME_H * scale)
    offset_x = (win_w - draw_w) // 2
    offset_y = (win_h - draw_h) // 2
    return scale, offset_x, offset_y


def screen_to_logical(mouse_pos, scale, offset):
    """Convert a screen mouse position -> the game's logical coordinates."""
    mx, my = mouse_pos
    ox, oy = offset
    lx = (mx - ox) / scale
    ly = (my - oy) / scale
    return (lx, ly)


def main():
    pygame.init()
    pygame.display.set_caption(TITLE)

    fullscreen = START_FULLSCREEN
    if fullscreen:
        window = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
    else:
        window = pygame.display.set_mode(WINDOWED_SIZE, pygame.RESIZABLE)

    # The logical surface we always draw on.
    game_surface = pygame.Surface((GAME_W, GAME_H))

    clock = pygame.time.Clock()
    game = GameManager()
    running = True

    while running:
        dt = clock.tick(FPS) / 1000.0

        # Recompute the scale every frame (handles resizing).
        scale, ox, oy = compute_scale(window.get_size())
        mouse_logical = screen_to_logical(pygame.mouse.get_pos(), scale, (ox, oy))

        # 1. INPUT
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_f:
                    # Toggle fullscreen <-> windowed.
                    fullscreen = not fullscreen
                    if fullscreen:
                        window = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
                    else:
                        window = pygame.display.set_mode(WINDOWED_SIZE, pygame.RESIZABLE)
                elif event.key == pygame.K_ESCAPE and fullscreen:
                    fullscreen = False
                    window = pygame.display.set_mode(WINDOWED_SIZE, pygame.RESIZABLE)
                else:
                    game.handle_event(event, mouse_logical)

            elif event.type == pygame.VIDEORESIZE and not fullscreen:
                window = pygame.display.set_mode((event.w, event.h), pygame.RESIZABLE)

            else:
                game.handle_event(event, mouse_logical)

        # 2. UPDATE
        game.update(dt, mouse_logical)

        # 3. DRAW: onto the logical surface, then scale up to the window.
        game.draw(game_surface)

        window.fill((0, 0, 0))  # letterbox black bars
        scaled = pygame.transform.smoothscale(
            game_surface, (int(GAME_W * scale), int(GAME_H * scale)))
        window.blit(scaled, (ox, oy))
        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
