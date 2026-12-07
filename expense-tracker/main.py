from __future__ import annotations

import math
import tkinter as tk
from datetime import date, datetime
from tkinter import messagebox, ttk

from database import ExpenseDatabase

CATEGORIES = ("Food", "Travel", "Shopping", "Bills", "Other")


class ExpenseTrackerApp:
    """Simple Tkinter desktop GUI for tracking expenses."""

    def __init__(
        self,
        root: tk.Tk,
        db: ExpenseDatabase | None = None,
    ) -> None:
        self.root = root
        self.db = db or ExpenseDatabase()

        self.root.title("Expense Tracker")
        self.root.geometry("720x520")
        self.root.minsize(640, 440)

        self.total_var = tk.StringVar(value="$0.00")
        self.month_total_var = tk.StringVar(value="$0.00")

        self.amount_var = tk.StringVar()
        self.category_var = tk.StringVar(value=CATEGORIES[0])
        self.description_var = tk.StringVar()
        self.date_var = tk.StringVar(value=date.today().strftime("%Y-%m-%d"))

        self._build_ui()
        self.refresh_expenses()

    def _build_ui(self) -> None:
        container = ttk.Frame(self.root, padding=12)
        container.pack(fill=tk.BOTH, expand=True)

        # Top summary bar
        summary_frame = ttk.LabelFrame(container, text="Summary", padding=10)
        summary_frame.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(summary_frame, text="Total Spent:", font=("Segoe UI", 10, "bold")).grid(
            row=0, column=0, sticky=tk.W, padx=(0, 6)
        )
        self.total_label = ttk.Label(
            summary_frame, textvariable=self.total_var, font=("Segoe UI", 11, "bold")
        )
        self.total_label.grid(row=0, column=1, sticky=tk.W, padx=(0, 28))

        current_month_str = date.today().strftime("%Y-%m")
        ttk.Label(
            summary_frame,
            text=f"Current Month ({current_month_str}):",
            font=("Segoe UI", 10, "bold"),
        ).grid(row=0, column=2, sticky=tk.W, padx=(0, 6))
        self.month_total_label = ttk.Label(
            summary_frame, textvariable=self.month_total_var, font=("Segoe UI", 11, "bold")
        )
        self.month_total_label.grid(row=0, column=3, sticky=tk.W)

        # Add expense form
        form_frame = ttk.LabelFrame(container, text="Add Expense", padding=10)
        form_frame.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(form_frame, text="Amount ($):").grid(row=0, column=0, sticky=tk.W, padx=(0, 6), pady=4)
        self.amount_entry = ttk.Entry(form_frame, textvariable=self.amount_var, width=14)
        self.amount_entry.grid(row=0, column=1, sticky=tk.W, padx=(0, 14), pady=4)

        ttk.Label(form_frame, text="Category:").grid(row=0, column=2, sticky=tk.W, padx=(0, 6), pady=4)
        self.category_combo = ttk.Combobox(
            form_frame,
            textvariable=self.category_var,
            values=CATEGORIES,
            state="readonly",
            width=14,
        )
        self.category_combo.grid(row=0, column=3, sticky=tk.W, padx=(0, 14), pady=4)

        ttk.Label(form_frame, text="Date (YYYY-MM-DD):").grid(
            row=0, column=4, sticky=tk.W, padx=(0, 6), pady=4
        )
        self.date_entry = ttk.Entry(form_frame, textvariable=self.date_var, width=14)
        self.date_entry.grid(row=0, column=5, sticky=tk.W, pady=4)

        ttk.Label(form_frame, text="Description:").grid(row=1, column=0, sticky=tk.W, padx=(0, 6), pady=4)
        self.description_entry = ttk.Entry(form_frame, textvariable=self.description_var)
        self.description_entry.grid(row=1, column=1, columnspan=4, sticky=tk.EW, padx=(0, 14), pady=4)

        self.add_button = ttk.Button(form_frame, text="Add Expense", command=self.handle_add_expense)
        self.add_button.grid(row=1, column=5, sticky=tk.E, pady=4)

        form_frame.columnconfigure(4, weight=1)

        for entry in (self.amount_entry, self.description_entry, self.date_entry):
            entry.bind("<Return>", lambda _event: self.handle_add_expense())

        # Expenses table
        table_frame = ttk.LabelFrame(container, text="Saved Expenses", padding=10)
        table_frame.pack(fill=tk.BOTH, expand=True)

        columns = ("id", "date", "category", "description", "amount")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", selectmode="browse")

        self.tree.heading("id", text="ID")
        self.tree.heading("date", text="Date")
        self.tree.heading("category", text="Category")
        self.tree.heading("description", text="Description")
        self.tree.heading("amount", text="Amount")

        self.tree.column("id", width=55, anchor=tk.CENTER, stretch=False)
        self.tree.column("date", width=105, anchor=tk.CENTER, stretch=False)
        self.tree.column("category", width=105, anchor=tk.CENTER, stretch=False)
        self.tree.column("description", width=290, anchor=tk.W, stretch=True)
        self.tree.column("amount", width=105, anchor=tk.E, stretch=False)

        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Action bar
        action_frame = ttk.Frame(container)
        action_frame.pack(fill=tk.X, pady=(10, 0))

        self.delete_button = ttk.Button(
            action_frame, text="Delete Selected", command=self.handle_delete_expense
        )
        self.delete_button.pack(side=tk.RIGHT)

        self.amount_entry.focus_set()

    def _validate_inputs(self) -> tuple[float, str, str, str] | None:
        raw_amount = self.amount_var.get().strip()
        if not raw_amount:
            messagebox.showerror("Invalid Input", "Amount is required.")
            return None

        try:
            amount = float(raw_amount)
        except ValueError:
            messagebox.showerror("Invalid Input", "Amount must be a valid number.")
            return None

        if not math.isfinite(amount) or amount <= 0:
            messagebox.showerror("Invalid Input", "Amount must be greater than zero.")
            return None

        category = self.category_var.get().strip()
        if category not in CATEGORIES:
            messagebox.showerror("Invalid Input", "Please select a valid category.")
            return None

        raw_date = self.date_var.get().strip()
        if not raw_date:
            messagebox.showerror("Invalid Input", "Date is required (YYYY-MM-DD).")
            return None

        try:
            normalized_date = datetime.strptime(raw_date, "%Y-%m-%d").strftime("%Y-%m-%d")
        except ValueError:
            messagebox.showerror("Invalid Input", "Date must be in YYYY-MM-DD format.")
            return None

        description = self.description_var.get().strip()
        return round(amount, 2), category, description, normalized_date

    def handle_add_expense(self) -> bool:
        """Validate form fields, save the expense, and refresh the display."""
        validated = self._validate_inputs()
        if validated is None:
            return False

        amount, category, description, expense_date = validated
        self.db.add_expense(
            amount=amount,
            category=category,
            description=description,
            expense_date=expense_date,
        )

        self.amount_var.set("")
        self.description_var.set("")
        self.category_var.set(CATEGORIES[0])
        self.date_var.set(date.today().strftime("%Y-%m-%d"))
        self.amount_entry.focus_set()

        self.refresh_expenses()
        return True

    def handle_delete_expense(self) -> bool:
        """Delete the currently selected expense from the table and database."""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Please select an expense to delete.")
            return False

        item_values = self.tree.item(selected[0], "values")
        if not item_values:
            return False

        expense_id = int(item_values[0])
        self.db.delete_expense(expense_id)
        self.refresh_expenses()
        return True

    def refresh_expenses(self) -> None:
        """Reload all expenses into the table and update total displays."""
        for row_id in self.tree.get_children():
            self.tree.delete(row_id)

        for expense in self.db.get_all_expenses():
            self.tree.insert(
                "",
                tk.END,
                values=(
                    expense["id"],
                    expense["date"],
                    expense["category"],
                    expense["description"],
                    f"${expense['amount']:.2f}",
                ),
            )

        total_all, total_month = self.db.get_totals()
        self.total_var.set(f"${total_all:,.2f}")
        self.month_total_var.set(f"${total_month:,.2f}")


def main() -> None:
    root = tk.Tk()
    ExpenseTrackerApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
