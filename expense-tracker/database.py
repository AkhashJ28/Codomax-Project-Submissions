from __future__ import annotations

import sqlite3
from contextlib import closing
from datetime import date
from pathlib import Path
from typing import Any

DEFAULT_DB_PATH = Path(__file__).resolve().parent / "expenses.db"


class ExpenseDatabase:
    """SQLite persistence layer for the Expense Tracker."""

    def __init__(self, db_path: str | Path = DEFAULT_DB_PATH) -> None:
        self.db_path = Path(db_path)
        self.init_db()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def init_db(self) -> None:
        """Create the expenses table if it does not already exist."""
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        with closing(self._connect()) as conn:
            with conn:
                conn.execute(
                    """
                    CREATE TABLE IF NOT EXISTS expenses (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        amount REAL NOT NULL,
                        category TEXT NOT NULL,
                        description TEXT NOT NULL DEFAULT '',
                        date TEXT NOT NULL
                    )
                    """
                )

    def add_expense(
        self,
        amount: float,
        category: str,
        description: str,
        expense_date: str,
    ) -> int:
        """Insert a new expense record and return its generated ID."""
        with closing(self._connect()) as conn:
            with conn:
                cursor = conn.execute(
                    """
                    INSERT INTO expenses (amount, category, description, date)
                    VALUES (?, ?, ?, ?)
                    """,
                    (round(amount, 2), category, description, expense_date),
                )
                return int(cursor.lastrowid)

    def get_all_expenses(self) -> list[dict[str, Any]]:
        """Return all saved expenses ordered by date (newest first), then ID."""
        with closing(self._connect()) as conn:
            rows = conn.execute(
                """
                SELECT id, date, category, description, amount
                FROM expenses
                ORDER BY date DESC, id DESC
                """
            ).fetchall()
        return [dict(row) for row in rows]

    def delete_expense(self, expense_id: int) -> bool:
        """Delete an expense by ID. Returns True if a row was deleted."""
        with closing(self._connect()) as conn:
            with conn:
                cursor = conn.execute(
                    "DELETE FROM expenses WHERE id = ?",
                    (expense_id,),
                )
                return cursor.rowcount > 0

    def get_totals(self, year_month: str | None = None) -> tuple[float, float]:
        """Return (total_spent, current_month_spent)."""
        month_prefix = year_month or date.today().strftime("%Y-%m")
        with closing(self._connect()) as conn:
            total_all = conn.execute(
                "SELECT COALESCE(SUM(amount), 0.0) FROM expenses"
            ).fetchone()[0]
            total_month = conn.execute(
                "SELECT COALESCE(SUM(amount), 0.0) FROM expenses WHERE substr(date, 1, 7) = ?",
                (month_prefix,),
            ).fetchone()[0]
        return float(total_all), float(total_month)
