import json
import os
import shutil
import tempfile
from pathlib import Path
from expense import DEFAULT_CATEGORIES, CATEGORIES, Expense, add_category

BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "data" / "expenses.json"
CATEGORIES_FILE = BASE_DIR / "data" / "categories.json"
_has_skipped_records = False


def _atomic_write_json(target_path: Path, payload) -> None:
    target_path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_path = tempfile.mkstemp(
        dir=str(target_path.parent),
        prefix=f".{target_path.stem}_",
        suffix=".tmp",
    )
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as file:
            json.dump(payload, file, indent=4)
        os.replace(tmp_path, target_path)
    except Exception:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)
        raise


def save_categories():
    custom_categories = [cat for cat in CATEGORIES if cat not in DEFAULT_CATEGORIES]
    _atomic_write_json(CATEGORIES_FILE, custom_categories)


def load_categories():
    try:
        with open(CATEGORIES_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)
    except (FileNotFoundError, json.JSONDecodeError, OSError):
        return
    if not isinstance(data, list):
        return
    for item in data:
        if isinstance(item, str):
            try:
                add_category(item)
            except ValueError:
                continue


def save_expenses(expenses):
    global _has_skipped_records
    if _has_skipped_records and DATA_FILE.exists():
        backup_file = DATA_FILE.with_suffix(".json.bak")
        shutil.copy2(DATA_FILE, backup_file)
        _has_skipped_records = False
    data = [expense.to_dict() for expense in expenses]
    _atomic_write_json(DATA_FILE, data)


def load_expenses():
    global _has_skipped_records
    _has_skipped_records = False
    load_categories()
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)
    except (FileNotFoundError, json.JSONDecodeError, OSError):
        return []

    if not isinstance(data, list):
        return []

    scanned_data = []
    seen_ids = set()
    for item in data:
        if not isinstance(item, dict):
            _has_skipped_records = True
            continue
        try:
            expense = Expense.from_dict(item)
        except (ValueError, TypeError, KeyError):
            _has_skipped_records = True
            continue
        key = expense.expense_id.upper()
        if key in seen_ids:
            _has_skipped_records = True
            continue
        seen_ids.add(key)
        scanned_data.append(expense)

    return scanned_data
