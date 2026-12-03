"""Focused tests for calorie math and database behavior."""

import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path

import calculations
import database


class CalorieCalculationTests(unittest.TestCase):
    def test_calculates_and_rounds_serving_calories(self):
        self.assertEqual(calculations.calculate_calories(123.4, 1.5), 185.1)

    def test_rejects_invalid_servings_and_negative_calories(self):
        with self.assertRaises(ValueError):
            calculations.calculate_calories(100, 0)
        with self.assertRaises(ValueError):
            calculations.calculate_calories(-1, 1)
        with self.assertRaises(ValueError):
            calculations.calculate_calories(float("nan"), 1)

    def test_empty_average_is_zero(self):
        self.assertEqual(calculations.calculate_average([]), 0)


class DatabaseTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp_dir.name) / "test.db"
        database.initialize_database(self.db_path)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_food_log_daily_total_and_seven_day_chart(self):
        food_id = database.add_food("Oats", 150, self.db_path)
        target_day = date(2026, 12, 2)
        database.log_food(food_id, 2, 300, target_day, self.db_path)

        self.assertEqual(database.get_daily_total(target_day, self.db_path), 300)
        self.assertEqual(database.get_daily_logs(target_day, self.db_path)[0]["name"], "Oats")
        weekly = database.get_weekly_totals(target_day, self.db_path)
        self.assertEqual(len(weekly), 7)
        self.assertEqual(weekly[-1], (target_day.isoformat(), 300))
        self.assertEqual(weekly[-2], ((target_day - timedelta(days=1)).isoformat(), 0))
        stats = database.get_weekly_entry_stats(target_day, self.db_path)
        self.assertEqual(stats["entry_count"], 1)
        self.assertEqual(stats["total_calories"], 300)
        self.assertEqual(stats["average_calories"], 300)

    def test_log_can_be_updated_and_deleted(self):
        food_id = database.add_food("Apple", 95, self.db_path)
        log_id = database.log_food(food_id, 1, 95, date(2026, 12, 2), self.db_path)

        self.assertEqual(database.update_log(log_id, 2, 190, self.db_path), 1)
        self.assertEqual(database.get_daily_total(date(2026, 12, 2), self.db_path), 190)
        self.assertEqual(database.delete_log(log_id, self.db_path), 1)
        self.assertEqual(database.get_daily_total(date(2026, 12, 2), self.db_path), 0)


if __name__ == "__main__":
    unittest.main()
