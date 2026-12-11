"""Personal Expense & Budget Tracker CLI for Internship Task 3."""

import argparse
import json
from pathlib import Path


class ExpenseTracker:
    """Manage personal expenses and persist records to a JSON file."""

    def __init__(self, storage_path: str | Path | None = None) -> None:
        self.storage_path = Path(storage_path) if storage_path else None
        self.expenses: list[dict] = []
        self._next_id: int = 1
        if self.storage_path is not None:
            self.load()

    def add_expense(self, description: str, amount: float, category: str) -> dict:
        """Validate and add a new expense entry."""
        cleaned_desc = description.strip()
        if not cleaned_desc:
            raise ValueError("Expense description cannot be empty.")
        if amount <= 0:
            raise ValueError("Expense amount must be greater than zero.")

        cleaned_category = category.strip().title() if category.strip() else "General"
        expense = {
            "id": self._next_id,
            "description": cleaned_desc,
            "amount": round(float(amount), 2),
            "category": cleaned_category,
        }
        self.expenses.append(expense)
        self._next_id += 1
        self.save()
        return expense

    def list_expenses(self) -> list[dict]:
        """Return a shallow copy of all recorded expenses."""
        return list(self.expenses)

    def get_total_spent(self) -> float:
        """Return the total amount spent across all expenses."""
        return round(sum(item["amount"] for item in self.expenses), 2)

    def save(self) -> None:
        """Save expenses to the configured JSON storage path."""
        if self.storage_path is None:
            return
        self.storage_path.parent.mkdir(parents=True, exist_ok=True)
        payload = {"next_id": self._next_id, "expenses": self.expenses}
        self.storage_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    def load(self) -> None:
        """Load expenses from JSON if the file exists."""
        if self.storage_path is None or not self.storage_path.exists():
            return
        data = json.loads(self.storage_path.read_text(encoding="utf-8"))
        self.expenses = data.get("expenses", [])
        self._next_id = data.get("next_id", len(self.expenses) + 1)


def print_expenses(expenses: list[dict]) -> None:
    """Print expenses in a readable table-like format."""
    if not expenses:
        print("No expenses recorded yet.")
        return

    for item in expenses:
        print(
            f"[{item['id']}] {item['description']} | "
            f"{item['category']} | ${item['amount']:.2f}"
        )


def run_demo() -> None:
    """Run a quick non-interactive demo in memory."""
    tracker = ExpenseTracker()
    tracker.add_expense("Groceries", 45.50, "food")
    tracker.add_expense("Bus pass", 18.00, "transport")
    tracker.add_expense("Python book", 24.99, "education")

    print("=== Smart Expense Tracker Demo ===")
    print_expenses(tracker.list_expenses())
    print(f"\nTotal Spent: ${tracker.get_total_spent():.2f}")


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

    tracker = ExpenseTracker("expenses_data.json")
    print("Welcome to the Smart Expense & Budget Tracker!")

    while True:
        print("\n1. Add expense")
        print("2. View all expenses")
        print("3. View total spent")
        print("4. Exit")
        choice = input("Choose (1-4): ").strip()

        if choice == "1":
            desc = input("Description: ")
            amount_raw = input("Amount ($): ").strip()
            category = input("Category (e.g., Food, Transport): ")
            try:
                expense = tracker.add_expense(desc, float(amount_raw), category)
                print(f"Added #{expense['id']}: {expense['description']} (${expense['amount']:.2f})")
            except ValueError as err:
                print(f"Error: {err}")
        elif choice == "2":
            print_expenses(tracker.list_expenses())
        elif choice == "3":
            print(f"Total spent: ${tracker.get_total_spent():.2f}")
        elif choice == "4":
            print("Goodbye!")
            break
        else:
            print("Invalid option. Please choose 1-4.")


if __name__ == "__main__":
    main()
