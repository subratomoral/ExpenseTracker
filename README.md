# ExpenseTracker

A lightweight, modular Python CLI application for recording, viewing, searching, filtering, sorting, and analyzing personal expenses with atomic JSON persistence.

## Project Structure

```text
ExpenseTracker/
│
├── main.py                     # Interactive menu CLI entry point
├── expense.py                  # Expense model, category helpers, and field validators
├── expense_manager.py          # CRUD, category management, monthly reports, and sorting
├── storage.py                  # Atomic JSON load/save persistence layer
├── tests/
│   └── test_expense_tracker.py # Unit tests (stdlib unittest)
│
├── data/
│   ├── expenses.json           # Stored expense records (ignored by git)
│   └── categories.json         # Custom user-added categories (ignored by git)
│
├── .gitignore
└── README.md
```

## Features

- **Interactive Menu**: Add, view all, search by ID, delete with confirmation, calculate total, filter by category, get expense count, monthly expenses, category breakdown, and sort expenses (`0` to exit).
- **Monthly Analytics**: View expenses and total spend for any month/year, plus category-wise totals and percentage breakdowns.
- **Sorting**: Sort all expenses by `date` or `amount` in ascending or descending order.
- **Validated Input**: Validates alphabetic titles, finite amounts (`>= 0.01`), `DD-MM-YYYY` dates, normalized categories, and unique expense IDs.
- **Custom Categories**: Prompts to add unknown categories dynamically and persists them in `data/categories.json`.
- **Safe JSON Persistence**: Writes atomically via a temporary file and `os.replace` relative to the project directory, while skipping corrupted individual entries on load.
- **Zero External Dependencies**: Uses only the Python 3.9+ standard library.

## Quick Start

Run the interactive tracker from the project directory (or pass its path from anywhere):

```bash
cd ExpenseTracker
python3 main.py
```

Run the test suite:

```bash
python3 -m unittest discover -s tests -v
```
