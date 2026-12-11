"""Personal Expense & Budget Tracker CLI for Internship Task 3."""

import argparse
import json
import math
from pathlib import Path


class ExpenseTracker:
    """Manage personal expenses, budget tracking, and JSON persistence."""

    def __init__(self, storage_path: str | Path | None = None) -> None:
        self.storage_path = Path(storage_path) if storage_path else None
        self.expenses: list[dict] = []
        self._next_id: int = 1
        self.budget: float = 0.0
        if self.storage_path is not None:
            self.load()

    @staticmethod
    def _validate_positive_amount(amount: float, label: str = "Amount") -> float:
        """Ensure amount is a finite positive number (rejecting booleans/NaN/inf)."""
        if isinstance(amount, bool):
            raise ValueError(f"{label} must be a valid number, not a boolean.")
        try:
            numeric = float(amount)
        except (TypeError, ValueError) as exc:
            raise ValueError(f"{label} must be a valid number.") from exc

        if not math.isfinite(numeric) or numeric <= 0:
            raise ValueError(f"{label} must be greater than zero.")
        return round(numeric, 2)

    def add_expense(self, description: str, amount: float, category: str) -> dict:
        """Validate and add a new expense entry."""
        cleaned_desc = description.strip()
        if not cleaned_desc:
            raise ValueError("Expense description cannot be empty.")

        validated_amount = self._validate_positive_amount(amount, "Expense amount")
        cleaned_category = category.strip().title() if category.strip() else "General"

        expense = {
            "id": self._next_id,
            "description": cleaned_desc,
            "amount": validated_amount,
            "category": cleaned_category,
        }
        self.expenses.append(expense)
        self._next_id += 1
        self.save()
        return expense

    def delete_expense(self, expense_id: int) -> dict:
        """Delete an expense by ID and return the removed entry."""
        for index, item in enumerate(self.expenses):
            if item["id"] == expense_id:
                removed = self.expenses.pop(index)
                self.save()
                return removed
        raise ValueError(f"Expense with ID {expense_id} was not found.")

    def list_expenses(self, category: str | None = None) -> list[dict]:
        """Return all expenses, or filter case-insensitively by category."""
        if category is None or not category.strip():
            return list(self.expenses)

        target = category.strip().title()
        return [item for item in self.expenses if item["category"] == target]

    def get_total_spent(self) -> float:
        """Return the total amount spent across all expenses."""
        return round(sum(item["amount"] for item in self.expenses), 2)

    def get_category_breakdown(self) -> dict[str, float]:
        """Return total spending per category, sorted from highest to lowest."""
        totals: dict[str, float] = {}
        for item in self.expenses:
            cat = item["category"]
            totals[cat] = round(totals.get(cat, 0.0) + item["amount"], 2)

        return dict(sorted(totals.items(), key=lambda pair: (-pair[1], pair[0])))

    def set_budget(self, amount: float) -> float:
        """Set a positive budget limit and persist it."""
        self.budget = self._validate_positive_amount(amount, "Budget")
        self.save()
        return self.budget

    def get_budget_status(self) -> dict:
        """Calculate remaining budget, usage percentage, and overspend flag."""
        total_spent = self.get_total_spent()
        if self.budget <= 0:
            return {
                "budget": 0.0,
                "total_spent": total_spent,
                "remaining": 0.0,
                "percent_used": 0.0,
                "is_over_budget": False,
            }

        remaining = round(self.budget - total_spent, 2)
        percent_used = round((total_spent / self.budget) * 100, 1)
        return {
            "budget": self.budget,
            "total_spent": total_spent,
            "remaining": remaining,
            "percent_used": percent_used,
            "is_over_budget": total_spent > self.budget,
        }

    def save(self) -> None:
        """Save budget and expenses to the configured JSON storage path."""
        if self.storage_path is None:
            return
        self.storage_path.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "next_id": self._next_id,
            "budget": self.budget,
            "expenses": self.expenses,
        }
        self.storage_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    def load(self) -> None:
        """Load budget and expenses from JSON if the file exists."""
        if self.storage_path is None or not self.storage_path.exists():
            return

        raw_text = self.storage_path.read_text(encoding="utf-8").strip()
        if not raw_text:
            return

        try:
            data = json.loads(raw_text)
        except json.JSONDecodeError as exc:
            raise ValueError(f"Corrupted JSON data in {self.storage_path}.") from exc

        if not isinstance(data, dict) or not isinstance(data.get("expenses", []), list):
            raise ValueError(f"Invalid expense data structure in {self.storage_path}.")

        self.expenses = data.get("expenses", [])
        self._next_id = int(data.get("next_id", len(self.expenses) + 1))
        self.budget = float(data.get("budget", 0.0))


def print_expenses(expenses: list[dict]) -> None:
    """Print expenses in a readable list format."""
    if not expenses:
        print("No expenses recorded yet.")
        return

    for item in expenses:
        print(
            f"[{item['id']}] {item['description']} | "
            f"{item['category']} | ${item['amount']:.2f}"
        )


def print_summary(tracker: ExpenseTracker) -> None:
    """Display total spending, category breakdown, and budget status."""
    status = tracker.get_budget_status()
    print(f"Total Spent: ${status['total_spent']:.2f}")

    if status["budget"] > 0:
        state = "OVER BUDGET!" if status["is_over_budget"] else "Within budget"
        print(
            f"Budget: ${status['budget']:.2f} | Remaining: ${status['remaining']:.2f} "
            f"({status['percent_used']}% used - {state})"
        )
    else:
        print("Budget: Not set")

    breakdown = tracker.get_category_breakdown()
    if breakdown:
        print("Category Breakdown:")
        for category, total in breakdown.items():
            print(f"  - {category}: ${total:.2f}")


def run_demo() -> None:
    """Run a quick non-interactive demo in memory."""
    tracker = ExpenseTracker()
    tracker.set_budget(120.00)
    tracker.add_expense("Groceries", 45.50, "food")
    tracker.add_expense("Bus pass", 18.00, "transport")
    tracker.add_expense("Python book", 24.99, "education")
    tracker.add_expense("Coffee", 4.50, "FOOD")

    print("=== Smart Expense Tracker Demo ===")
    print_expenses(tracker.list_expenses())
    print()
    print_summary(tracker)


def main() -> None:
    """Run demo mode or the interactive CLI."""
    parser = argparse.ArgumentParser(description="Smart Expense & Budget Tracker")
    parser.add_argument(
        "--demo",
        action="store_true",
        help="Run a sample demonstration and exit.",
    )
    args = parser.parse_args()

    if args.demo:
        run_demo()
        return

    try:
        tracker = ExpenseTracker("expenses_data.json")
    except ValueError as err:
        print(f"Warning: {err} Starting with an empty tracker.")
        tracker = ExpenseTracker()

    print("Welcome to the Smart Expense & Budget Tracker!")

    while True:
        print("\n1. Add expense")
        print("2. View all expenses")
        print("3. Filter by category")
        print("4. Delete an expense")
        print("5. Set budget")
        print("6. View summary & budget status")
        print("7. Exit")
        choice = input("Choose (1-7): ").strip()

        if choice == "1":
            desc = input("Description: ")
            amount_raw = input("Amount ($): ").strip()
            category = input("Category (e.g., Food, Transport): ")
            try:
                expense = tracker.add_expense(desc, float(amount_raw), category)
                print(
                    f"Added #{expense['id']}: {expense['description']} "
                    f"(${expense['amount']:.2f})"
                )
            except ValueError as err:
                print(f"Error: {err}")
        elif choice == "2":
            print_expenses(tracker.list_expenses())
        elif choice == "3":
            category = input("Enter category to filter: ")
            print_expenses(tracker.list_expenses(category=category))
        elif choice == "4":
            id_raw = input("Enter expense ID to delete: ").strip()
            try:
                removed = tracker.delete_expense(int(id_raw))
                print(f"Deleted #{removed['id']}: {removed['description']}")
            except ValueError as err:
                print(f"Error: {err}")
        elif choice == "5":
            budget_raw = input("Enter budget amount ($): ").strip()
            try:
                budget = tracker.set_budget(float(budget_raw))
                print(f"Budget set to ${budget:.2f}")
            except ValueError as err:
                print(f"Error: {err}")
        elif choice == "6":
            print_summary(tracker)
        elif choice == "7":
            print("Goodbye!")
            break
        else:
            print("Invalid option. Please choose 1-7.")


if __name__ == "__main__":
    main()
