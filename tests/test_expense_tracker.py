import json
import sys
import tempfile
import unittest
from datetime import datetime
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
if str(PROJECT_DIR) not in sys.path:
    sys.path.insert(0, str(PROJECT_DIR))

import expense as expense_module
import expense_manager as manager_module
import storage
from expense import DEFAULT_CATEGORIES, CATEGORIES, Expense
from expense_manager import ExpenseManager


class ExpenseTrackerTests(unittest.TestCase):
    def setUp(self):
        self.tmp_dir = tempfile.TemporaryDirectory()
        self.data_dir = Path(self.tmp_dir.name) / "data"
        self.orig_data_file = storage.DATA_FILE
        self.orig_cat_file = storage.CATEGORIES_FILE

        storage.DATA_FILE = self.data_dir / "expenses.json"
        storage.CATEGORIES_FILE = self.data_dir / "categories.json"
        CATEGORIES[:] = list(DEFAULT_CATEGORIES)

    def tearDown(self):
        storage.DATA_FILE = self.orig_data_file
        storage.CATEGORIES_FILE = self.orig_cat_file
        CATEGORIES[:] = list(DEFAULT_CATEGORIES)
        self.tmp_dir.cleanup()

    def test_expense_validation(self):
        with self.assertRaises(ValueError):
            Expense("EXP-1", "3", 100, "Food", datetime(2026, 12, 26))
        with self.assertRaises(ValueError):
            Expense("EXP-1", "Tea", 0.004, "Food", datetime(2026, 12, 26))
        with self.assertRaises(ValueError):
            Expense("EXP-1", "Tea", float("nan"), "Food", datetime(2026, 12, 26))
        with self.assertRaises(ValueError):
            Expense("EXP-1", "Tea", 10, "Food", datetime(500, 12, 26))

        self.assertEqual(expense_module.normalize_category("fast food"), "Fast Food")

        exp = Expense("EXP-1", "Tea", 12.345, "food", datetime(2026, 12, 26), "snack")
        self.assertEqual(exp.amount, 12.35)
        self.assertEqual(exp.category, "Food")

    def test_crud_and_case_insensitive_id(self):
        mgr = ExpenseManager()
        exp = Expense("EXP-ABC12345", "Lunch", 250, "Food", datetime(2026, 12, 26))
        mgr.add_expense(exp)

        self.assertEqual(mgr.get_expense_count(), 1)
        self.assertIsNotNone(mgr.find_expense("exp-abc12345"))
        self.assertTrue(mgr.delete_expense("exp-abc12345"))
        self.assertEqual(mgr.get_expense_count(), 0)

    def test_custom_category_persists_across_reload(self):
        mgr = ExpenseManager()
        cat = mgr.add_category("fitness")
        self.assertEqual(cat, "Fitness")

        exp = Expense("EXP-GYM1", "Gym", 1000, cat, datetime(2026, 12, 26))
        mgr.add_expense(exp)

        CATEGORIES[:] = list(DEFAULT_CATEGORIES)
        reloaded = ExpenseManager()
        self.assertEqual(reloaded.get_expense_count(), 1)
        self.assertEqual(len(reloaded.filter_by_category("fitness")), 1)

    def test_monthly_summary_breakdown_and_sorting(self):
        mgr = ExpenseManager()
        mgr.add_expense(Expense("EXP-1", "Rent", 3000, "Bills", datetime(2026, 12, 1)))
        mgr.add_expense(Expense("EXP-2", "Dinner", 1000, "Food", datetime(2026, 12, 15)))
        mgr.add_expense(Expense("EXP-3", "Bus", 200, "Travel", datetime(2026, 11, 10)))

        self.assertEqual(mgr.get_total_monthly_expenses_amount(12, 2026), 4000.0)
        self.assertEqual(mgr.get_total_monthly_expenses_amount(1, 2026), 0.0)

        with self.assertRaises(ValueError):
            mgr.get_monthly_expenses(12, -123)

        breakdown = mgr.get_category_breakdown(12, 2026)
        self.assertEqual(breakdown["Bills"]["total"], 3000.0)
        self.assertEqual(breakdown["Bills"]["percentage"], 75.0)
        self.assertEqual(breakdown["Food"]["percentage"], 25.0)

        by_amount_desc = mgr.sort_expenses("amount", descending=True)
        self.assertEqual([e.expense_id for e in by_amount_desc], ["EXP-1", "EXP-2", "EXP-3"])

        by_date_asc = mgr.sort_expenses("date", descending=False)
        self.assertEqual([e.expense_id for e in by_date_asc], ["EXP-3", "EXP-1", "EXP-2"])

    def test_corrupt_records_skipped_and_deduplicated(self):
        self.data_dir.mkdir(parents=True, exist_ok=True)
        valid = Expense("EXP-1", "Book", 300, "Education", datetime(2026, 12, 1)).to_dict()
        payload = [
            valid,
            valid,
            {"expense_id": "EXP-BAD", "title": "NoDate", "amount": 50, "category": "Food"},
            "not-a-dict",
        ]
        storage.DATA_FILE.write_text(json.dumps(payload), encoding="utf-8")

        mgr = ExpenseManager()
        self.assertEqual(mgr.get_expense_count(), 1)

        mgr.add_expense(Expense("EXP-2", "Pen", 20, "Education", datetime(2026, 12, 2)))
        backup_file = storage.DATA_FILE.with_suffix(".json.bak")
        self.assertTrue(backup_file.exists())

    def test_remove_category_rollback_helper(self):
        mgr = ExpenseManager()
        mgr.add_category("Subscriptions")
        self.assertIn("Subscriptions", CATEGORIES)
        mgr.remove_category("Subscriptions")
        self.assertNotIn("Subscriptions", CATEGORIES)

    def test_rollback_on_save_failure(self):
        mgr = ExpenseManager()
        orig_save = manager_module.save_expenses

        def fail_save(_):
            raise PermissionError("read-only")

        manager_module.save_expenses = fail_save
        try:
            with self.assertRaises(PermissionError):
                mgr.add_expense(Expense("EXP-1", "Tea", 20, "Food", datetime(2026, 12, 1)))
            self.assertEqual(mgr.get_expense_count(), 0)
        finally:
            manager_module.save_expenses = orig_save


if __name__ == "__main__":
    unittest.main()
