# Smart Expense & Budget Tracker (Task 3)

A beginner-friendly, practical Python command-line application for tracking personal expenses, organizing spending by category, monitoring a budget, and persisting records in JSON — built and verified with AI-assisted development practices for **Internship Task 3**.

---

## Project Description

**Smart Expense & Budget Tracker** (`expense_tracker.py`) helps users record daily expenses, categorize them consistently, set a budget limit, view category-wise totals, and detect overspending early. The project uses only Python's standard library (`argparse`, `json`, `math`, `pathlib`, and `unittest`) so anyone can run and test it immediately with zero external dependencies.

All accepted AI suggestions and the reasoning behind each review decision are documented in [AI_SUGGESTION_NOTES.md](AI_SUGGESTION_NOTES.md).

---

## Features

- **Add & Delete Expenses:** Record expenses with validation for descriptions, positive finite amounts, and auto-incrementing IDs, or delete entries by ID.
- **Case-Insensitive Category Filtering:** Normalizes categories (e.g., `"food"` and `"FOOD"` both map to `"Food"`) for clean filtering and grouping.
- **Category Breakdown:** Summarizes spending per category sorted from highest spend to lowest.
- **Budget Tracking & Overspend Alerts:** Set a spending limit and view remaining balance, percentage used (safely returning `0.0%` if no budget is set), and whether you are within or over budget.
- **JSON Persistence:** Automatically saves and reloads expenses and budget state in `expenses_data.json`, with safe handling for blank or corrupted JSON files.
- **Demo & Interactive Modes:** Supports both a quick non-interactive `--demo` mode and a menu-driven interactive CLI.

---

## Project Structure

```text
Smart-Expense-Tracker-Task3/
├── .gitignore                # Excludes Python cache, local data files, and editor artifacts
├── AI_SUGGESTION_NOTES.md    # Detailed review notes for every accepted AI suggestion
├── README.md                 # Project documentation, examples, and testing guide
├── expense_tracker.py        # Main ExpenseTracker application and CLI
└── test_expense_tracker.py   # Automated unittest suite (10 unit tests)
```

---

## Installation

No third-party packages are required. You only need Python 3 installed (tested with Python 3.14).

1. Open a terminal in the project folder:
   ```bash
   cd Smart-Expense-Tracker-Task3
   ```
2. Verify Python is available:
   ```bash
   python --version
   ```

---

## Execution Instructions

### Run the Quick Demo Mode
Runs an in-memory sample workflow showing expenses, budget status, and category breakdown:
```bash
python expense_tracker.py --demo
```

### Run the Interactive Application
Launches the interactive 7-option CLI menu and persists data to `expenses_data.json`:
```bash
python expense_tracker.py
```

---

## Example Output

Output from running `python expense_tracker.py --demo`:

```text
=== Smart Expense Tracker Demo ===
[1] Groceries | Food | $45.50
[2] Bus pass | Transport | $18.00
[3] Python book | Education | $24.99
[4] Coffee | Food | $4.50

Total Spent: $92.99
Budget: $120.00 | Remaining: $27.01 (77.5% used - Within budget)
Category Breakdown:
  - Food: $50.00
  - Education: $24.99
  - Transport: $18.00
```

---

## Testing Instructions

Run the complete automated test suite using Python's built-in `unittest` module:

```bash
python -m unittest test_expense_tracker.py -v
```

All **10 unit tests** verify:
- Expense creation, rounding, ID assignment, and category normalization
- Rejection of empty descriptions and invalid amounts (`0`, negative, `bool`, `NaN`, `inf`, non-numeric strings)
- Deleting expenses and raising `ValueError` on missing IDs
- Case-insensitive category filtering and sorted category breakdowns
- Budget status calculation for unset, within-budget, and over-budget states
- Invalid budget rejection
- JSON persistence across sessions, blank files, and corrupted JSON error handling

---

## Learning Outcomes

- **Structured Python Design:** Separated core business logic (`ExpenseTracker` class) from CLI I/O (`main`, `print_expenses`, `print_summary`) so the logic is easy to unit test.
- **Critical Review of AI Suggestions:** Learned to inspect AI-generated code for subtle edge cases (such as `bool` passing numeric checks, `NaN`/`inf` floats, and division by zero when no budget is set) before accepting changes.
- **Automated Testing:** Practiced writing isolated `unittest` test cases—including temporary directory file tests (`tempfile.TemporaryDirectory`)—to prove behavior before committing.
- **Clean Git Workflow:** Practiced making focused, meaningful commits paired with a `.gitignore` file to keep cache and local runtime data out of version control.
