# Fitness & Calorie Tracker

A small command-line food diary built with Python's standard library and SQLite.
It lets you maintain a food catalog, log servings, review daily calorie totals,
and view a seven-day calorie chart. Food log entries retain the calories they
had when logged, so updating a catalog item does not rewrite your history.

## Run

```powershell
python main.py
```

The application creates `fitness_tracker.db` in this folder on first run.
Use **Add food to catalog** to enter a food and its calories per serving, then
choose **Log food** to record servings. Daily totals use the computer's local
date; the weekly chart includes today and the previous six days.
The weekly report also shows total calories, daily average, number of food
entries, and average calories per entry. Enter `q` or choose **Quit** to exit.

## Run tests

```powershell
python -m unittest -v
```

## Concepts demonstrated

The project applies variables and core data types, strings and formatting,
lists, dictionaries, functions, modules and imports, global constants,
`if`/`elif`/`else`, `while` and `for` loops, `break`, `return`, `*args`,
lambdas, `map`, list/dictionary comprehensions, type casting, `try`/`except`,
`ValueError`, `strip()`/`lower()`, f-strings, built-in functions (`print`,
`input`, `sum`, `len`, `list`, `round`), list `append()` and dictionary `get()`,
docstrings, `datetime`, `statistics.mean`, `if __name__ == "__main__"`,
tuple unpacking, and conditional expressions.

SQLite examples include connections/cursors, `CREATE TABLE`, `INSERT`,
`SELECT`, `UPDATE`, `DELETE`, `WHERE`, primary/foreign keys, autoincrement,
constraints, `REAL`/`TEXT`, parameterized queries, commits/closes, `fetchone`,
`fetchall`, `rowcount`, `JOIN`, `COUNT`/`SUM`/`AVG`, `GROUP BY`, and
`ORDER BY`.
