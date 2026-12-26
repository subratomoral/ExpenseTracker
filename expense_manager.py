from storage import load_expenses, save_categories, save_expenses
from expense import (
    DEFAULT_CATEGORIES,
    CATEGORIES,
    Expense,
    add_category,
    normalize_category,
)
import uuid


class ExpenseManager:
    def __init__(self):
        self.expenses = load_expenses()

    def generate_expense_id(self) -> str:
        while True:
            new_expense_id = f"EXP-{uuid.uuid4().hex[:8].upper()}"

            if not any(
                expense.expense_id == new_expense_id for expense in self.expenses
            ):
                return new_expense_id

    def add_expense(self, expense):

        if not isinstance(expense, Expense):
            raise TypeError("Invalid expense object")

        for existing_expense in self.expenses:
            if existing_expense.expense_id.upper() == expense.expense_id.upper():
                raise ValueError("Duplicate Expense ID")

        self.expenses.append(expense)
        try:
            save_expenses(self.expenses)
        except OSError:
            self.expenses.pop()
            raise

    def get_all_expenses(self):
        return self.expenses.copy()

    def find_expense(self, expense_id):

        if not isinstance(expense_id, str):
            raise TypeError("Expense id must be a valid string")
        expense_id = expense_id.strip()
        if not expense_id:
            raise ValueError("Expense id can't be Empty")

        target_id = expense_id.upper()
        for existing_expense in self.expenses:
            if existing_expense.expense_id.upper() == target_id:
                return existing_expense
        return None

    def delete_expense(self, expense_id):
        if not isinstance(expense_id, str):
            raise TypeError("Expense id must be a valid string")
        expense_id = expense_id.strip()
        if not expense_id:
            raise ValueError("Expense id can't be Empty")

        target_id = expense_id.upper()
        for idx, existing_expense in enumerate(self.expenses):
            if existing_expense.expense_id.upper() == target_id:
                removed = self.expenses.pop(idx)
                try:
                    save_expenses(self.expenses)
                except OSError:
                    self.expenses.insert(idx, removed)
                    raise
                return True
        raise ValueError("Expense not found. Deletion failed!")

    def calculate_total(self):
        return round(sum(expense.amount for expense in self.expenses), 2)

    def filter_by_category(self, category):
        if not isinstance(category, str):
            raise TypeError("category must be a string")
        category = normalize_category(category)
        if category not in CATEGORIES:
            raise ValueError("Invalid expense category")
        filtered_category = []
        for existing_expense in self.expenses:
            if existing_expense.category == category:
                filtered_category.append(existing_expense)
        return filtered_category

    def add_category(self, category: str) -> str:
        already_present = normalize_category(category) in CATEGORIES
        normalized = add_category(category)
        if not already_present:
            try:
                save_categories()
            except OSError:
                CATEGORIES.remove(normalized)
                raise
        return normalized

    def remove_category(self, category: str) -> None:
        normalized = normalize_category(category)
        if normalized in CATEGORIES and normalized not in DEFAULT_CATEGORIES:
            CATEGORIES.remove(normalized)
            try:
                save_categories()
            except OSError:
                CATEGORIES.append(normalized)
                raise

    def get_expense_count(self):
        return len(self.expenses)

    def get_monthly_expenses(self, month, year):
        month_expense = []

        if (
            not isinstance(month, int)
            or isinstance(month, bool)
            or not 1 <= month <= 12
        ):
            raise ValueError("Month must be between 1 and 12")
        if (
            isinstance(year, bool)
            or not isinstance(year, int)
            or not 1000 <= year <= 9999
        ):
            raise ValueError("Year must be a valid 4-digit integer")

        for existing_expense in self.expenses:
            if (
                existing_expense.date.month == month
                and existing_expense.date.year == year
            ):
                month_expense.append(existing_expense)

        return month_expense

    def get_total_monthly_expenses_amount(self, month, year):
        monthly_expense = self.get_monthly_expenses(month, year)
        if not monthly_expense:
            return 0.0
        return round(sum(expense.amount for expense in monthly_expense), 2)

    def get_category_breakdown(self, month, year):
        monthly_expense = self.get_monthly_expenses(month, year)
        if not monthly_expense:
            return {}
        category_total = {}
        for expense in monthly_expense:
            category = expense.category
            category_total[category] = round(
                category_total.get(category, 0.0) + expense.amount, 2
            )

        monthly_total = sum(category_total.values())
        breakdown = {}
        for category, total in category_total.items():
            percentage = (total / monthly_total) * 100

            breakdown[category] = {"total": total, "percentage": round(percentage, 2)}

        return breakdown

    def sort_expenses(self, sort_by: str, descending: bool = False) -> list[Expense]:

        if not isinstance(sort_by, str):
            raise TypeError("Sort option must be a string")

        sort_by = sort_by.strip().lower()

        if sort_by not in ("date", "amount"):
            raise ValueError("Sort by must be either 'date' or 'amount'")

        if not isinstance(descending, bool):
            raise TypeError("Descending must be a boolean")

        if sort_by == "date":
            return sorted(
                self.expenses, key=lambda expense: expense.date, reverse=descending
            )

        return sorted(
            self.expenses, key=lambda expense: expense.amount, reverse=descending
        )
