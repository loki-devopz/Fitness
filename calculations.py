"""Calorie calculations used by the tracker."""

from math import isfinite
from statistics import mean


def calculate_calories(calories_per_serving, servings):
    """Return calories for the requested number of servings."""
    if not isfinite(calories_per_serving) or not isfinite(servings):
        raise ValueError("Calories and servings must be finite numbers.")
    if calories_per_serving < 0:
        raise ValueError("Calories per serving cannot be negative.")
    if servings <= 0:
        raise ValueError("Servings must be greater than zero.")
    return round(calories_per_serving * servings, 2)


def calculate_average(values):
    """Return the average of values, or zero when there are no values."""
    return round(mean(values), 2) if values else 0
