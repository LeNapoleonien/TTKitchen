"""
recipes.py
----------
The game's "recipe book": the list of everything a customer can order.

A recipe = a name + an ORDERED list of ingredients.
We keep the order because it is used by the "hard" version of assembly (stacking
the burger in the right order). For the easy version, we compare ingredients
regardless of order.

To add a dish to the game, just add an entry here. No other part of the code
needs changing: that's the point of centralizing the data.
"""

# All clickable ingredients available in the kitchen.
# The order of this list = the display order of the buttons on screen.
ALL_INGREDIENTS = [
    "pain_bas",
    "steak",
    "fromage",
    "salade",
    "tomate",
    "pain_haut",
    "frites",
    "soda",
]

# The catalog of possible recipes.
# Each key is the displayed name; the value is the required ingredient list.
RECIPES = {
    "Cheeseburger": ["pain_bas", "steak", "fromage", "pain_haut"],
    "Garden Burger": ["pain_bas", "steak", "salade", "tomate", "pain_haut"],
    "Fries Combo": ["pain_bas", "steak", "fromage", "pain_haut", "frites"],
    "Full Meal": ["pain_bas", "steak", "fromage", "pain_haut", "frites", "soda"],
    "Snack": ["frites", "soda"],
}


def recipe_names():
    """Return the list of recipe names (to pick one at random)."""
    return list(RECIPES.keys())


def get_ingredients(recipe_name):
    """Return the ingredient list of a given recipe."""
    return RECIPES[recipe_name]
