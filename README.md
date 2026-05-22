# T&T Kitchen 🍔

A fast-food cooking game made with **pygame**, built as a university project.
Customers arrive, place an illustrated order with a patience timer, and you have
to assemble the right plate before they get angry and leave.

## Run the game

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

> Uses `pygame-ce` (the maintained community edition of pygame). Fully
> compatible with classic `pygame` (`pip install pygame`).

## Controls

- **Mouse**: click ingredients, then SERVE or CLEAR.
- **F**: toggle fullscreen / windowed.
- **Esc**: exit fullscreen.
- The window is resizable by dragging.

## How to play

- Customers appear at the counter, each with an order and a **patience bar**
  that drains (a seconds countdown is shown).
- As patience drops, the customer's mood changes: their face goes from happy ->
  neutral -> annoyed -> angry, and the bar color follows.
- In the **kitchen** (bottom), click ingredients to fill the **tray**. Click
  **SERVE**: the plate is offered to the customers; the one whose order matches
  is served (score popup + speed bonus).
- **CLEAR** empties the tray.
- A customer who leaves angry costs a **life**. At zero lives: Game Over.

## Code architecture

Rule: **one class / one file = one responsibility**.

```
cooking_game/
├── main.py                  # Game loop + FULLSCREEN handling (scaling)
├── requirements.txt
├── assets/                  # images, sounds, fonts (empty: everything is code-drawn)
└── game/
    ├── settings.py          # Constants: palette, sizes, timings, resolution
    ├── game_manager.py      # Orchestrator: states, score, spawning, effects
    ├── customer.py          # The customer: state machine + patience + appearance
    ├── order.py             # An order and its matching logic
    ├── kitchen.py           # Assembly: ingredient buttons + tray
    ├── recipes.py           # Recipe catalog (the data)
    ├── graphics.py          # Drawing toolkit (food, characters, panels)
    ├── effects.py           # Ephemeral effects: score popups, screen flash
    └── ui.py                # HUD + customer cards (pure drawing, no state changes)
```

### The 4 key ideas (useful for the oral defense)

1. **The game loop** (`main.py`): 60 times/second, always INPUT -> UPDATE ->
   DRAW, strictly separated phases. The `dt` (time elapsed per frame) makes the
   timers reliable on any machine.

2. **Fullscreen via a logical surface** (`main.py` + `settings.py`): everything
   is drawn on a fixed 1280x720 surface, then SCALED UP to fill the screen while
   keeping the aspect ratio (letterbox). The mouse is converted back into
   logical coordinates. As a result, layout is computed at ONE resolution and
   fullscreen "just works" everywhere.

3. **State machines**: the game has screens (MENU / PLAYING / GAME_OVER) and
   each customer has states (ARRIVING / WAITING / LEAVING_*). One active state at
   a time: replaces piles of `if` statements with clear logic.

4. **Single source of truth**: a customer's mood is never stored, it is
   *computed* from the remaining patience (`customer.py`). Fewer variables to
   sync = fewer bugs.

### Note on graphics

Everything is **drawn in code** (pygame shapes in `graphics.py`): no image files
needed, the project runs as-is. The `assets/` folder is there if you want to
switch to real sprites later (load with `pygame.image.load`).

## Possible improvements

- Replace the drawn characters/food with real **sprites**.
- Add **sounds** (click, happy/angry customer) via `pygame.mixer`.
- Increasing difficulty: shrink `SPAWN_INTERVAL` and `CUSTOMER_PATIENCE` over
  time (in `game_manager.py`).
- Save the **high score** to a file.
- A patience penalty when serving a wrong plate.
