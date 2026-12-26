from datetime import datetime
from math import isfinite

DEFAULT_CATEGORIES = (
    "Food",
    "Travel",
    "Shopping",
    "Education",
    "Health",
    "Entertainment",
    "Bills",
    "Other",
)
CATEGORIES: list[str] = list(DEFAULT_CATEGORIES)


def normalize_category(category: str) -> str:
    if not isinstance(category, str):
        raise ValueError("Category must be a string")
    return category.strip().title()


def add_category(category: str) -> str:
    normalized = normalize_category(category)
    if not normalized or not any(ch.isalpha() for ch in normalized):
        raise ValueError("Category must be a valid non-empty name")
    if normalized not in CATEGORIES:
        CATEGORIES.append(normalized)
    return normalized


class Expense:
    def __init__(
        self,
        expense_id: str,
        title: str,
        amount: float,
        category: str,
        date: datetime,
        description: str = "",
    ):

        if not isinstance(expense_id, str) or not expense_id.strip():
            raise ValueError("Expense ID can't be empty")

        if not isinstance(title, str) or not title.strip():
            raise ValueError("Title can't be empty")

        if not any(ch.isalpha() for ch in title):
            raise ValueError("Title must contain at least one letter")

        category = normalize_category(category)

        if category not in CATEGORIES:
            raise ValueError("Invalid Expense Category")

        if isinstance(amount, bool) or not isinstance(amount, (int, float)):
            raise ValueError("Amount must be numeric")

        if not isfinite(amount) or amount < 0.01:
            raise ValueError("Amount must be finite and at least 0.01")

        if not isinstance(date, datetime):
            raise ValueError("Date must be a valid datetime")

        if not 1000 <= date.year <= 9999:
            raise ValueError("Date year must be a valid 4-digit year")

        if not isinstance(description, str):
            raise ValueError("Description must be a string")

        self.expense_id = expense_id.strip()
        self.title = title.strip()
        self.amount = round(float(amount), 2)
        self.category = category
        self.date = date
        self.description = description.strip()

    def to_dict(self) -> dict:
        return {
            "expense_id": self.expense_id,
            "title": self.title,
            "amount": self.amount,
            "category": self.category,
            "date": self.date.isoformat(),
            "description": self.description,
        }

    @classmethod
    def from_dict(cls, data: dict):
        return cls(
            expense_id=data["expense_id"],
            title=data["title"],
            amount=data["amount"],
            category=data["category"],
            date=datetime.fromisoformat(data["date"]),
            description=data.get("description", ""),
        )
