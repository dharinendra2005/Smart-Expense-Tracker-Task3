# AI Suggestion Review Notes

This document logs every AI suggestion reviewed and accepted during the development of **Smart Expense & Budget Tracker** (`expense_tracker.py` and `test_expense_tracker.py`) for Internship Task 3.

---

## Accepted Suggestion 1: Strict Finite Numeric Validation (`_validate_positive_amount`)

- **What the suggestion is:**
  Add a shared helper method `ExpenseTracker._validate_positive_amount(amount, label)` that rejects `bool` values, checks `math.isfinite(numeric)`, ensures `numeric > 0`, and rounds to 2 decimal places.
- **Why it was accepted:**
  In Python, `bool` is a subclass of `int` (`True == 1`), and special float values like `float("nan")` or `float("inf")` do not trigger `amount <= 0` for `NaN` or pass `> 0` for `inf`. Reviewing this suggestion caught edge cases that a simple `amount <= 0` check would miss, while avoiding duplicate validation code across `add_expense` and `set_budget`.
- **What the code does:**
  Rejects booleans with a clear `ValueError`, converts inputs to `float`, verifies the value is finite and strictly greater than zero, and returns `round(numeric, 2)`.
- **How it improves the project:**
  Protects both expense entries and budget values from invalid numeric inputs (`NaN`, `inf`, `True`/`False`, negative numbers, or non-numeric strings) and keeps currency totals clean.

---

## Accepted Suggestion 2: Budget Tracking with Zero-Budget Guard (`set_budget` and `get_budget_status`)

- **What the suggestion is:**
  Add `set_budget(amount)` and `get_budget_status()` to calculate remaining balance, percentage used, and an `is_over_budget` flag, while guarding against division by zero when no budget has been set (`budget == 0.0`).
- **Why it was accepted:**
  Tracking expenses is much more useful when compared against a spending limit. The initial naive calculation `(total_spent / self.budget) * 100` would raise a `ZeroDivisionError` before a user sets a budget, so we accepted the guarded version that returns `0.0%` and `is_over_budget: False` when `budget <= 0`.
- **What the code does:**
  Validates and stores `self.budget` (persisting it in JSON), then computes `remaining`, `percent_used`, and `is_over_budget` safely.
- **How it improves the project:**
  Transforms the app into a practical personal budget monitor with clear overspending warnings and crash-free empty-budget behavior.

---

## Accepted Suggestion 3: Case-Insensitive Category Filtering & Sorted Breakdown (`list_expenses` and `get_category_breakdown`)

- **What the suggestion is:**
  Normalize categories using `.strip().title()` on creation and filtering, and add `get_category_breakdown()` sorted from highest to lowest spend.
- **Why it was accepted:**
  In real usage, beginners may enter `"food"`, `"Food"`, and `" FOOD "` for the same category. Normalizing categories prevents duplicate category buckets and makes filtering forgiving.
- **What the code does:**
  `list_expenses(category=...)` filters expenses matching the normalized category name, and `get_category_breakdown()` sums totals per category sorted by descending spend (and alphabetically on ties).
- **How it improves the project:**
  Gives accurate category totals and lets users quickly identify their top spending categories.

---

## Accepted Suggestion 4: Explicit Expense Deletion (`delete_expense`)

- **What the suggestion is:**
  Add `delete_expense(expense_id)` to remove an entry by ID, save the updated data, and raise a `ValueError` if the ID does not exist.
- **Why it was accepted:**
  Users need a way to remove accidental entries. Raising `ValueError` instead of returning `None` ensures missing IDs are reported clearly instead of failing silently.
- **What the code does:**
  Iterates through `self.expenses`, removes the matching item using `pop(index)`, persists changes with `self.save()`, and returns the deleted dictionary.
- **How it improves the project:**
  Makes the tracker forgiving of user input mistakes while keeping error handling consistent and testable.

---

## Accepted Suggestion 5: Safe JSON File Loading (`load`)

- **What the suggestion is:**
  Handle empty files gracefully and catch `json.JSONDecodeError` or malformed non-dict/non-list structures in `load()`, raising a descriptive `ValueError`.
- **Why it was accepted:**
  Raw file reads crash with cryptic `JSONDecodeError` or `AttributeError` messages if a storage file is empty or edited incorrectly by hand.
- **What the code does:**
  Returns cleanly if the file does not exist or is blank, parses JSON safely, validates the expected structure (`dict` containing a `list` of expenses), and raises a clear `ValueError` if corrupted.
- **How it improves the project:**
  Improves reliability and allows the CLI startup to warn the user cleanly instead of crashing.
