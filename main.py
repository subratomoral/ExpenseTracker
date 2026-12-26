from datetime import datetime
from math import isfinite
from expense import CATEGORIES, Expense, normalize_category
from expense_manager import ExpenseManager

YES_CONFIRMATIONS = {"y", "yes"}
NO_CONFIRMATIONS = {"n", "no"}


def display_category_breakdown(breakdown: dict) -> None:
    print("\n----------------------------------")

    for category, details in breakdown.items():
        print(f"Category   : {category}")
        print(f"Total      : ₹{details['total']:.2f}")
        print(f"Percentage : {details['percentage']:.2f}%")
        print("----------------------------------")


def display_all(expense: Expense) -> None:
    print("-----------------------")
    print("Expense Id  :", expense.expense_id)
    print("Title       :", expense.title)
    print(f"Amount      : ₹{expense.amount:.2f}")
    print("Category    :", expense.category)
    print("Date        :", expense.date.strftime("%d-%m-%Y"))
    print("Description :", expense.description)
    print()


def prompt_month_year() -> tuple[int, int]:
    month = int(input("Enter Month: "))
    if not 1 <= month <= 12:
        raise ValueError("Invalid month. Please enter a month between 1 and 12.")

    year = int(input("Enter Year: "))
    if not 1000 <= year <= 9999:
        raise ValueError("Invalid year. Please enter a valid 4-digit year.")

    return month, year


def main() -> None:
    manager = ExpenseManager()

    try:
        while True:
            print("\n================ ExpenseTracker ================")
            print("1. Add Expense")
            print("2. View All Expenses")
            print("3. Search Expense")
            print("4. Delete Expense")
            print("5. Calculate Total")
            print("6. Filter by Category")
            print("7. Get Expense Count")
            print("8. Get Monthly Expenses")
            print("9. Get Category Breakdown")
            print("10. Sort Expenses")
            print("0. Exit")

            try:
                ch = int(input("Enter Choice:\n"))
            except ValueError:
                print("Please enter a valid numeric choice.")
                continue
            if ch == 1:
                expense_id = manager.generate_expense_id()

                title = input("Enter Title: ").strip()
                if not title or not any(c.isalpha() for c in title):
                    print("Title must be non-empty and contain at least one letter.")
                    continue

                try:
                    amount = float(input("Enter Amount: "))
                    if not isfinite(amount) or amount < 0.01:
                        raise ValueError
                except ValueError:
                    print("Please Enter a valid Amount (at least 0.01)")
                    continue

                raw_category = input(
                    f"Enter Category ({'/'.join(CATEGORIES)}): "
                ).strip()
                if not raw_category or not any(c.isalpha() for c in raw_category):
                    print("Invalid category. Please enter a valid category name.")
                    continue

                category = normalize_category(raw_category)
                pending_new_category = None
                if category not in CATEGORIES:
                    confirm = (
                        input(
                            f"Unknown category '{category}'. Do you want to add it? (Yes/No): "
                        )
                        .strip()
                        .lower()
                    )
                    if confirm in YES_CONFIRMATIONS:
                        pending_new_category = category
                    elif confirm in NO_CONFIRMATIONS:
                        print("Category not added. Please try again.")
                        continue
                    else:
                        print("Invalid confirmation. Please enter Yes or No.")
                        continue

                date_input = input("Enter expense date (DD-MM-YYYY): ").strip()

                try:
                    expense_date = datetime.strptime(date_input, "%d-%m-%Y")
                    if not 1000 <= expense_date.year <= 9999:
                        raise ValueError
                except ValueError:
                    print("Invalid date or year! Use DD-MM-YYYY (year 1000-9999).")
                    continue
                description = input("Enter Description: ").strip()
                added_category = None
                try:
                    if pending_new_category is not None:
                        category = manager.add_category(pending_new_category)
                        added_category = category
                    expense = Expense(
                        expense_id, title, amount, category, expense_date, description
                    )
                    manager.add_expense(expense)
                    if added_category is not None:
                        print(f"Category '{added_category}' added.")
                    print("Expense Added Successfully")

                except (ValueError, TypeError, OSError) as error:
                    if added_category is not None:
                        try:
                            manager.remove_category(added_category)
                        except OSError:
                            pass
                    print("Error:", error)
            elif ch == 2:
                print("-----All Expenses:-----")
                expenses = manager.get_all_expenses()

                if not expenses:
                    print("No expenses available.")
                else:
                    for expense in expenses:
                        display_all(expense)

            elif ch == 3:
                expense_id = input("Enter Expense id: ").strip()
                try:
                    current_expense = manager.find_expense(expense_id)
                except ValueError:
                    print("Expense id can't be Empty")
                    continue
                if current_expense:
                    display_all(current_expense)
                else:
                    print("No Expense found")
            elif ch == 4:
                expense_id = input("Enter Expense id: ").strip()
                try:
                    existing_expense = manager.find_expense(expense_id)
                except ValueError as error:
                    print(error)
                    continue

                if existing_expense:
                    confirm = (
                        input("Do you want to delete this expense? (Yes/No): ")
                        .strip()
                        .lower()
                    )
                    if confirm in YES_CONFIRMATIONS:
                        try:
                            manager.delete_expense(expense_id)
                            print("Expense Deleted Successfully")
                        except (ValueError, OSError) as error:
                            print("Error:", error)
                    elif confirm in NO_CONFIRMATIONS:
                        print("Expense delete cancelled!")
                    else:
                        print("Invalid confirmation. Deletion cancelled.")
                else:
                    print("Expense not found")
            elif ch == 5:
                print(f"Total Expenses Amount: ₹{manager.calculate_total():.2f}")
            elif ch == 6:
                category = input(f"Enter Category ({'/'.join(CATEGORIES)}): ")
                try:
                    expenses = manager.filter_by_category(category)

                    if not expenses:
                        print("No expenses found in this category.")
                    else:
                        for expense in expenses:
                            display_all(expense)

                except ValueError as error:
                    print(error)

            elif ch == 7:
                print("Total Expense Count : ", manager.get_expense_count())

            elif ch == 8:
                try:
                    month, year = prompt_month_year()
                    expenses = manager.get_monthly_expenses(month, year)
                except ValueError as error:
                    print(error)
                    continue
                if expenses:
                    total = manager.get_total_monthly_expenses_amount(month, year)
                    print(
                        f"======Monthly Expense: =====\nMonth : {month} \tYear : {year} \nTotal Amount : ₹{total:.2f}"
                    )
                    for expense in expenses:
                        display_all(expense)
                else:
                    print("No Expense found in this month")

            elif ch == 9:
                try:
                    month, year = prompt_month_year()
                    breakdown = manager.get_category_breakdown(month, year)
                except ValueError as error:
                    print(error)
                    continue
                if breakdown:
                    total = manager.get_total_monthly_expenses_amount(month, year)
                    print(
                        f"======Category Breakdown: =====\nMonth : {month} \tYear : {year} \nTotal Amount : ₹{total:.2f}"
                    )
                    display_category_breakdown(breakdown)
                else:
                    print("No Expense found in this month")

            elif ch == 10:
                if manager.get_expense_count() == 0:
                    print("No expenses available.")
                    continue

                print("\n------ Sort Expenses ------")
                print("1. Sort by Date")
                print("2. Sort by Amount")

                try:
                    sort_choice = int(input("Enter Choice: "))

                    if sort_choice == 1:
                        sort_by = "date"
                    elif sort_choice == 2:
                        sort_by = "amount"
                    else:
                        print("Invalid sorting choice.")
                        continue

                    print("\n1. Ascending")
                    print("2. Descending")

                    order_choice = int(input("Enter Order: "))

                    if order_choice == 1:
                        descending = False
                    elif order_choice == 2:
                        descending = True
                    else:
                        print("Invalid sorting order.")
                        continue

                    expenses = manager.sort_expenses(sort_by, descending)

                    if expenses:
                        for expense in expenses:
                            display_all(expense)
                    else:
                        print("No expenses available.")

                except ValueError as error:
                    print("Error:", error)

            elif ch == 0:
                print("Exited.. Thank you for using Expense Tracker")
                break
            else:
                print("Invalid Choice.")
    except (EOFError, KeyboardInterrupt):
        print("\nExited.. Thank you for using Expense Tracker")


if __name__ == "__main__":
    main()
