"""Unit tests for expense_tracker.py."""

import tempfile
import unittest
from pathlib import Path

from expense_tracker import ExpenseTracker


class TestExpenseTracker(unittest.TestCase):
    """Test expense management, budget tracking, validation, and JSON persistence."""

    def setUp(self) -> None:
        self.tracker = ExpenseTracker()

    def test_add_expense_assigns_id_rounds_amount_and_normalizes_category(self) -> None:
        first = self.tracker.add_expense("  Lunch  ", 12.345, "  food ")
        second = self.tracker.add_expense("Notebook", 5, "")

        self.assertEqual(first["id"], 1)
        self.assertEqual(first["description"], "Lunch")
        self.assertEqual(first["amount"], 12.35)
        self.assertEqual(first["category"], "Food")
        self.assertEqual(second["id"], 2)
        self.assertEqual(second["category"], "General")

    def test_add_expense_rejects_empty_description(self) -> None:
        with self.assertRaises(ValueError):
            self.tracker.add_expense("   ", 10.0, "Food")

    def test_add_expense_rejects_invalid_amounts(self) -> None:
        for invalid in [0, -10.5, True, float("nan"), float("inf"), "abc"]:
            with self.subTest(invalid=invalid):
                with self.assertRaises(ValueError):
                    self.tracker.add_expense("Valid item", invalid, "Food")

    def test_delete_expense_removes_item_and_rejects_missing_id(self) -> None:
        t1 = self.tracker.add_expense("Coffee", 4.5, "Food")
        t2 = self.tracker.add_expense("Bus", 2.5, "Transport")

        removed = self.tracker.delete_expense(t1["id"])
        self.assertEqual(removed["id"], t1["id"])
        self.assertEqual(len(self.tracker.list_expenses()), 1)
        self.assertEqual(self.tracker.list_expenses()[0]["id"], t2["id"])

        with self.assertRaises(ValueError):
            self.tracker.delete_expense(999)

    def test_list_expenses_filters_case_insensitively(self) -> None:
        self.tracker.add_expense("Apples", 5.0, "FOOD")
        self.tracker.add_expense("Train", 15.0, "Transport")
        self.tracker.add_expense("Bread", 3.0, "food")

        food_items = self.tracker.list_expenses(category="  FoOd ")
        self.assertEqual(len(food_items), 2)
        self.assertEqual([item["description"] for item in food_items], ["Apples", "Bread"])

    def test_get_category_breakdown_sorts_highest_first(self) -> None:
        self.tracker.add_expense("Book", 30.0, "Education")
        self.tracker.add_expense("Dinner", 20.0, "Food")
        self.tracker.add_expense("Snack", 5.0, "food")
        self.tracker.add_expense("Metro", 10.0, "Transport")

        breakdown = self.tracker.get_category_breakdown()
        self.assertEqual(
            list(breakdown.items()),
            [("Education", 30.0), ("Food", 25.0), ("Transport", 10.0)],
        )

    def test_budget_status_handles_unset_within_and_over_budget(self) -> None:
        self.tracker.add_expense("Groceries", 40.0, "Food")

        unset_status = self.tracker.get_budget_status()
        self.assertEqual(unset_status["budget"], 0.0)
        self.assertEqual(unset_status["percent_used"], 0.0)
        self.assertFalse(unset_status["is_over_budget"])

        self.tracker.set_budget(100.0)
        within_status = self.tracker.get_budget_status()
        self.assertEqual(within_status["remaining"], 60.0)
        self.assertEqual(within_status["percent_used"], 40.0)
        self.assertFalse(within_status["is_over_budget"])

        self.tracker.add_expense("Laptop stand", 75.0, "Equipment")
        over_status = self.tracker.get_budget_status()
        self.assertEqual(over_status["remaining"], -15.0)
        self.assertEqual(over_status["percent_used"], 115.0)
        self.assertTrue(over_status["is_over_budget"])

    def test_set_budget_rejects_invalid_values(self) -> None:
        for invalid in [0, -50, False, float("nan")]:
            with self.subTest(invalid=invalid):
                with self.assertRaises(ValueError):
                    self.tracker.set_budget(invalid)

    def test_json_persistence_saves_and_reloads_state(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            storage_file = Path(tmpdir) / "expenses.json"

            first_session = ExpenseTracker(storage_file)
            first_session.set_budget(200.0)
            first_session.add_expense("Desk lamp", 29.99, "Home")
            first_session.add_expense("Tea", 6.01, "Food")

            reloaded = ExpenseTracker(storage_file)
            self.assertEqual(reloaded.budget, 200.0)
            self.assertEqual(len(reloaded.list_expenses()), 2)
            self.assertEqual(reloaded.get_total_spent(), 36.0)

            next_item = reloaded.add_expense("Pen", 2.0, "Office")
            self.assertEqual(next_item["id"], 3)

    def test_load_handles_blank_and_corrupted_json_files(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            blank_file = Path(tmpdir) / "blank.json"
            blank_file.write_text("   ", encoding="utf-8")
            blank_tracker = ExpenseTracker(blank_file)
            self.assertEqual(blank_tracker.list_expenses(), [])

            bad_file = Path(tmpdir) / "bad.json"
            bad_file.write_text("{not valid json", encoding="utf-8")
            with self.assertRaises(ValueError):
                ExpenseTracker(bad_file)


if __name__ == "__main__":
    unittest.main()
