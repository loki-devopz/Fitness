"""Command-line fitness and calorie tracker."""

from datetime import date
from math import isfinite
import sqlite3

import calculations
import database


MENU_OPTIONS = [
    "Add food to catalog",
    "Log food",
    "View today's food log",
    "Show weekly calorie chart",
    "Update a food log",
    "Delete a food log",
    "Update food calories",
    "Quit",
]


def show_menu(*options):
    print("\n=== Fitness & Calorie Tracker ===")
    for number, option in enumerate(options, start=1):
        print(f"{number}. {option}")


def read_number(prompt, minimum=None):
    """Read a numeric value and reject invalid or out-of-range input."""
    while True:
        try:
            value = float(input(prompt).strip())
            if not isfinite(value):
                print("Please enter a finite number.")
                continue
            if minimum is not None and value < minimum:
                print(f"Enter a value of at least {minimum}.")
                continue
            return value
        except ValueError:
            print("Please enter a valid number.")


def select_food():
    foods = database.get_foods()
    if not foods:
        print("Your food catalog is empty. Add a food first.")
        return None

    display_foods(*foods)
    try:
        food_id = int(input("Food ID: ").strip())
    except ValueError:
        print("Please enter a valid food ID.")
        return None

    food = next((item for item in foods if item["id"] == food_id), None)
    if food is None:
        print("That food ID is not in the catalog.")
    return food


def display_foods(*foods):
    for food in foods:
        print(
            f"  {food['id']}. {food['name']} "
            f"({food['calories_per_serving']:g} kcal/serving)"
        )


def add_food():
    name = input("Food name: ").strip()
    if not name:
        print("Food name cannot be empty.")
        return
    calories = read_number("Calories per serving: ", minimum=0)
    try:
        database.add_food(name, calories)
        print(f"Added {name} to your food catalog.")
    except sqlite3.IntegrityError as error:
        print(f"Could not add food: {error}")


def log_food():
    food = select_food()
    if food is None:
        return
    servings = read_number("Servings: ", minimum=0.01)
    calories = calculations.calculate_calories(
        food["calories_per_serving"], servings
    )
    database.log_food(food["id"], servings, calories)
    print(f"Logged {food['name']}: {calories:g} kcal.")


def show_daily_log():
    today = date.today().isoformat()
    logs = database.get_daily_logs()
    if logs:
        print(f"\nFood log for {today}:")
        for log in logs:
            print(
                f"  #{log['id']}  {log['name']} x {log['servings']:g} "
                f"= {log['calories']:g} kcal"
            )
    else:
        print(f"\nNo food logged for {today}.")
    print(f"Daily total: {database.get_daily_total():g} kcal")


def show_weekly_chart():
    week = database.get_weekly_totals()
    maximum = max((calories for _, calories in week), default=0)
    scale = 1 if maximum == 0 else max(1, round(maximum / 40))
    bars = []
    for day, calories in week:
        bars.append((day, calories, "#" * round(calories / scale)))
    print("\nCalories per day (each # is about "
          f"{scale} kcal; chart capped to readable width):")
    for day, calories, bar in bars:
        print(f"  {day} | {bar[:40]:<40} {calories:g}")

    daily_calories = list(map(lambda item: item[1], week))
    average = calculations.calculate_average(daily_calories)
    stats = database.get_weekly_entry_stats()
    print(f"7-day total: {sum(daily_calories):g} kcal")
    print(f"7-day daily average: {average:g} kcal")
    print(
        f"Food entries: {stats['entry_count']}; "
        f"average per entry: {stats['average_calories']:g} kcal"
    )


def update_food_log():
    show_daily_log()
    try:
        log_id = int(input("Log ID to update: ").strip())
    except ValueError:
        print("Please enter a valid log ID.")
        return
    servings = read_number("New servings: ", minimum=0.01)
    food = select_food()
    if food is None:
        return
    calories = calculations.calculate_calories(
        food["calories_per_serving"], servings
    )
    if database.update_log(log_id, servings, calories):
        print("Food log updated.")
    else:
        print("No matching log entry was found.")


def delete_food_log():
    show_daily_log()
    try:
        log_id = int(input("Log ID to delete: ").strip())
    except ValueError:
        print("Please enter a valid log ID.")
        return
    if database.delete_log(log_id):
        print("Food log deleted.")
    else:
        print("No matching log entry was found.")


def update_food_calories():
    foods = database.get_foods()
    if not foods:
        print("Your food catalog is empty.")
        return
    display_foods(*foods)
    try:
        food_id = int(input("Food ID to update: ").strip())
    except ValueError:
        print("Please enter a valid food ID.")
        return
    food = next((item for item in foods if item["id"] == food_id), None)
    if food is None:
        print("That food ID is not in the catalog.")
        return

    name = input(f"Food name [{food['name']}]: ").strip() or food["name"]
    calories = read_number(
        f"Calories per serving [{food['calories_per_serving']:g}]: ",
        minimum=0,
    )
    try:
        database.update_food(food_id, name, calories)
        print("Food catalog entry updated.")
    except sqlite3.IntegrityError as error:
        print(f"Could not update food: {error}")


def main():
    database.initialize_database()
    actions = {
        "1": add_food,
        "2": log_food,
        "3": show_daily_log,
        "4": show_weekly_chart,
        "5": update_food_log,
        "6": delete_food_log,
        "7": update_food_calories,
    }

    while True:
        show_menu(*MENU_OPTIONS)
        choice = input("Choose an option: ").strip().lower()
        if choice in (str(len(MENU_OPTIONS)), "q"):
            print("Take care of yourself. Goodbye!")
            break
        elif choice in actions:
            action = actions.get(choice)
        else:
            print("Choose a number from the menu.")
            continue
        try:
            action()
        except sqlite3.Error as error:
            print(f"Database error: {error}")


if __name__ == "__main__":
    main()
