# Expense Tracker

A simple desktop Expense Tracker built with Python, Tkinter, and SQLite.

## Features

- **Add Expense**: Enter amount, select a category (`Food`, `Travel`, `Shopping`, `Bills`, `Other`), add an optional description, and choose a date (defaults to today).
- **View Expenses**: Displays all saved expenses in a table (`ID`, `Date`, `Category`, `Description`, `Amount`).
- **Delete Expense**: Select any expense in the table and click **Delete Selected**.
- **Totals**: Automatically calculates and displays total spending and the current month's spending.
- **Persistent Storage**: Automatically creates and stores expenses in a local SQLite database (`expenses.db`).

## Project Structure

- `main.py` — Tkinter desktop GUI and input validation
- `database.py` — SQLite database initialization and CRUD operations
- `requirements.txt` — Dependency note (standard library only)
- `README.md` — Project documentation

## How to Run

Ensure Python 3.10+ (with Tkinter enabled) is installed, then run:

```bash
cd expense-tracker
python main.py
```
