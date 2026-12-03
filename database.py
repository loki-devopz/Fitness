"""SQLite storage helpers for the fitness and calorie tracker."""

import sqlite3
from datetime import date
from pathlib import Path


DB_PATH = Path(__file__).with_name("fitness_tracker.db")


def connect(db_path=DB_PATH):
    """Open a database connection with foreign-key checks enabled."""
    connection = sqlite3.connect(str(db_path))
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def initialize_database(db_path=DB_PATH):
    """Create the food catalog and food-log tables if they do not exist."""
    connection = connect(db_path)
    try:
        connection.executescript(
            """
            CREATE TABLE IF NOT EXISTS foods (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                calories_per_serving REAL NOT NULL CHECK (calories_per_serving >= 0)
            );

            CREATE TABLE IF NOT EXISTS food_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                food_id INTEGER NOT NULL,
                servings REAL NOT NULL CHECK (servings > 0),
                calories REAL NOT NULL CHECK (calories >= 0),
                logged_on TEXT NOT NULL,
                FOREIGN KEY (food_id) REFERENCES foods(id)
            );
            """
        )
        connection.commit()
    finally:
        connection.close()


def add_food(name, calories_per_serving, db_path=DB_PATH):
    """Add a food to the catalog and return its generated ID."""
    connection = connect(db_path)
    try:
        cursor = connection.execute(
            "INSERT INTO foods (name, calories_per_serving) VALUES (?, ?)",
            (name.strip(), calories_per_serving),
        )
        connection.commit()
        return cursor.lastrowid
    finally:
        connection.close()


def get_foods(db_path=DB_PATH):
    """Return catalog foods ordered by name."""
    connection = connect(db_path)
    try:
        return connection.execute(
            "SELECT id, name, calories_per_serving FROM foods ORDER BY name"
        ).fetchall()
    finally:
        connection.close()


def update_food(food_id, name, calories_per_serving, db_path=DB_PATH):
    """Update a catalog food and return the number of changed rows."""
    connection = connect(db_path)
    try:
        cursor = connection.execute(
            "UPDATE foods SET name = ?, calories_per_serving = ? WHERE id = ?",
            (name.strip(), calories_per_serving, food_id),
        )
        connection.commit()
        return cursor.rowcount
    finally:
        connection.close()


def log_food(food_id, servings, calories, logged_on=None, db_path=DB_PATH):
    """Create a food-log entry and return its generated ID."""
    day = (logged_on or date.today()).isoformat()
    connection = connect(db_path)
    try:
        cursor = connection.execute(
            """
            INSERT INTO food_logs (food_id, servings, calories, logged_on)
            VALUES (?, ?, ?, ?)
            """,
            (food_id, servings, calories, day),
        )
        connection.commit()
        return cursor.lastrowid
    finally:
        connection.close()


def get_daily_logs(logged_on=None, db_path=DB_PATH):
    """Return a day's entries, including food names, via a catalog join."""
    day = (logged_on or date.today()).isoformat()
    connection = connect(db_path)
    try:
        return connection.execute(
            """
            SELECT food_logs.id, foods.name, food_logs.servings,
                   food_logs.calories, food_logs.logged_on
            FROM food_logs
            JOIN foods ON foods.id = food_logs.food_id
            WHERE food_logs.logged_on = ?
            ORDER BY food_logs.id
            """,
            (day,),
        ).fetchall()
    finally:
        connection.close()


def get_daily_total(logged_on=None, db_path=DB_PATH):
    """Return the sum of calories logged for a day."""
    day = (logged_on or date.today()).isoformat()
    connection = connect(db_path)
    try:
        result = connection.execute(
            "SELECT COALESCE(SUM(calories), 0) FROM food_logs WHERE logged_on = ?",
            (day,),
        ).fetchone()
        return round(result[0], 2)
    finally:
        connection.close()


def get_weekly_totals(end_date=None, db_path=DB_PATH):
    """Return seven (date, calories) pairs, including days with no entries."""
    last_day = end_date or date.today()
    connection = connect(db_path)
    try:
        rows = connection.execute(
            """
            SELECT logged_on, SUM(calories) AS total
            FROM food_logs
            WHERE logged_on BETWEEN date(?, '-6 days') AND ?
            GROUP BY logged_on
            ORDER BY logged_on
            """,
            (last_day.isoformat(), last_day.isoformat()),
        ).fetchall()
        totals = {row["logged_on"]: round(row["total"], 2) for row in rows}
        return [
            (day.isoformat(), totals.get(day.isoformat(), 0))
            for day_number in range(6, -1, -1)
            for day in [date.fromordinal(last_day.toordinal() - day_number)]
        ]
    finally:
        connection.close()


def get_weekly_entry_stats(end_date=None, db_path=DB_PATH):
    """Return weekly log count, calorie sum, and average per food entry."""
    last_day = end_date or date.today()
    connection = connect(db_path)
    try:
        return connection.execute(
            """
            SELECT COUNT(*) AS entry_count,
                   COALESCE(SUM(calories), 0) AS total_calories,
                   COALESCE(AVG(calories), 0) AS average_calories
            FROM food_logs
            WHERE logged_on BETWEEN date(?, '-6 days') AND ?
            """,
            (last_day.isoformat(), last_day.isoformat()),
        ).fetchone()
    finally:
        connection.close()


def update_log(log_id, servings, calories, db_path=DB_PATH):
    """Update the servings and calories for a log entry."""
    connection = connect(db_path)
    try:
        cursor = connection.execute(
            "UPDATE food_logs SET servings = ?, calories = ? WHERE id = ?",
            (servings, calories, log_id),
        )
        connection.commit()
        return cursor.rowcount
    finally:
        connection.close()


def delete_log(log_id, db_path=DB_PATH):
    """Delete a food-log entry and return the number of changed rows."""
    connection = connect(db_path)
    try:
        cursor = connection.execute("DELETE FROM food_logs WHERE id = ?", (log_id,))
        connection.commit()
        return cursor.rowcount
    finally:
        connection.close()
