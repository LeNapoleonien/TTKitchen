"""
order.py
--------
Represents ONE order placed by a customer.

This class deals ONLY with the logic of an order: which ingredients are
requested, and whether a proposed plate matches. It draws nothing and knows
nothing about the customer: that's intentional (one class = one responsibility).
"""

import random
from . import recipes


class Order:
    def __init__(self, ordered_matters=True):
        """
        Create a random order by picking a recipe from the catalog.

        ordered_matters: if True, the ingredient order matters (hard).
                         if False, only the contents matter (easy).
        """
        self.recipe_name = random.choice(recipes.recipe_names())
        self.required = recipes.get_ingredients(self.recipe_name)
        self.ordered_matters = ordered_matters

    def matches(self, plate):
        """
        Compare a plate (list of ingredients placed by the player) to the order.
        Return True if it matches.

        plate: list of strings, e.g. ["pain_bas", "steak", "fromage", "pain_haut"]
        """
        if self.ordered_matters:
            # Strict comparison: same contents AND same order.
            return plate == self.required
        else:
            # Loose comparison: same contents, order irrelevant.
            # sorted() sorts both lists so they can be compared regardless of order.
            return sorted(plate) == sorted(self.required)

    def __repr__(self):
        # Handy for debugging: print(order) shows the recipe.
        return f"<Order {self.recipe_name}: {self.required}>"
