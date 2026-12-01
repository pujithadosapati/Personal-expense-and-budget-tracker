"""
Personal Expense & Budget Tracker
---------------------------------
A menu-driven Python application to manage daily expenses, monthly budgets,
category-wise spending, and spending summaries.

Storage:
- expenses.csv  : expense transactions
- budgets.json  : monthly category budgets

Run:
    python expense_tracker.py
"""

import csv
import json
import os
from datetime import datetime
from collections import defaultdict

EXPENSE_FILE = "expenses.csv"
BUDGET_FILE = "budgets.json"
DATE_FORMAT = "%Y-%m-%d"

CATEGORIES = [
    "Food", "Travel", "Shopping", "Education", "Bills",
    "Health", "Entertainment", "Other"
]

EXPENSE_FIELDS = ["id", "date", "category", "description", "amount"]


def load_expenses():
    """Load transactions from CSV. Return an empty list if the file is absent."""
    if not os.path.exists(EXPENSE_FILE):
        return []

    expenses = []
    try:
        with open(EXPENSE_FILE, "r", newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            for row in reader:
                try:
                    row["id"] = int(row["id"])
                    row["amount"] = float(row["amount"])
                    expenses.append(row)
                except (ValueError, KeyError):
                    print("Warning: Skipped an invalid row in expenses.csv.")
    except (OSError, csv.Error) as error:
        print(f"Could not read expenses: {error}")
    return expenses


def save_expenses(expenses):
    """Save all transactions to CSV."""
    try:
        with open(EXPENSE_FILE, "w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=EXPENSE_FIELDS)
            writer.writeheader()
            for expense in expenses:
                writer.writerow({
                    "id": expense["id"],
                    "date": expense["date"],
                    "category": expense["category"],
                    "description": expense["description"],
                    "amount": f'{expense["amount"]:.2f}'
                })
        return True
    except OSError as error:
        print(f"Could not save expenses: {error}")
        return False


def load_budgets():
    """Load monthly budgets from JSON."""
    if not os.path.exists(BUDGET_FILE):
        return {}
    try:
        with open(BUDGET_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)
        return data if isinstance(data, dict) else {}
    except (OSError, json.JSONDecodeError):
        print("Warning: budgets.json is missing or invalid. Starting with no budgets.")
        return {}


def save_budgets(budgets):
    """Save monthly budgets to JSON."""
    try:
        with open(BUDGET_FILE, "w", encoding="utf-8") as file:
            json.dump(budgets, file, indent=4)
        return True
    except OSError as error:
        print(f"Could not save budgets: {error}")
        return False


def get_next_id(expenses):
    return max((item["id"] for item in expenses), default=0) + 1


def input_date(prompt="Enter date (YYYY-MM-DD), or press Enter for today: "):
    while True:
        value = input(prompt).strip()
        if not value:
            return datetime.today().strftime(DATE_FORMAT)
        try:
            return datetime.strptime(value, DATE_FORMAT).strftime(DATE_FORMAT)
        except ValueError:
            print("Invalid date. Please use YYYY-MM-DD (example: 2026-12-01).")


def input_amount(prompt="Enter amount: "):
    while True:
        value = input(prompt).strip()
        try:
            amount = float(value)
            if amount <= 0:
                print("Amount must be greater than zero.")
                continue
            return round(amount, 2)
        except ValueError:
            print("Please enter a valid number, for example 125.50.")


def choose_category(current=None):
    print("\nAvailable categories:")
    for number, category in enumerate(CATEGORIES, start=1):
        print(f"{number}. {category}")
    if current:
        print(f"Current category: {current}")

    while True:
        choice = input("Choose category number: ").strip()
        if choice.isdigit() and 1 <= int(choice) <= len(CATEGORIES):
            return CATEGORIES[int(choice) - 1]
        print("Please choose a valid category number.")


def add_expense(expenses):
    print("\n--- Add Expense ---")
    date = input_date()
    category = choose_category()
    description = input("Enter description: ").strip()
    while not description:
        print("Description cannot be empty.")
        description = input("Enter description: ").strip()
    amount = input_amount()

    expenses.append({
        "id": get_next_id(expenses),
        "date": date,
        "category": category,
        "description": description,
        "amount": amount
    })
    if save_expenses(expenses):
        print("Expense added successfully.")


def display_expenses(expenses):
    if not expenses:
        print("\nNo expenses found.")
        return
    print("\n" + "-" * 78)
    print(f'{"ID":<5} {"DATE":<12} {"CATEGORY":<16} {"DESCRIPTION":<25} {"AMOUNT":>12}')
    print("-" * 78)
    for item in sorted(expenses, key=lambda x: (x["date"], x["id"]), reverse=True):
        description = item["description"][:24]
        print(f'{item["id"]:<5} {item["date"]:<12} {item["category"]:<16} '
              f'{description:<25} {item["amount"]:>12.2f}')
    print("-" * 78)


def find_expense(expenses, expense_id):
    return next((item for item in expenses if item["id"] == expense_id), None)


def edit_expense(expenses):
    print("\n--- Edit Expense ---")
    if not expenses:
        print("There are no expenses to edit.")
        return
    display_expenses(expenses)
    try:
        expense_id = int(input("Enter the ID to edit: "))
    except ValueError:
        print("Please enter a valid numeric ID.")
        return

    item = find_expense(expenses, expense_id)
    if not item:
        print("Expense ID not found.")
        return

    print("Press Enter to keep the existing value.")
    new_date = input(f'Date [{item["date"]}] (YYYY-MM-DD): ').strip()
    if new_date:
        try:
            item["date"] = datetime.strptime(new_date, DATE_FORMAT).strftime(DATE_FORMAT)
        except ValueError:
            print("Invalid date. No changes saved.")
            return

    print("Select a new category, or enter 0 to keep the current category.")
    print("0. Keep current category")
    for number, category in enumerate(CATEGORIES, start=1):
        print(f"{number}. {category}")
    category_choice = input(f'Category [{item["category"]}]: ').strip()
    if category_choice:
        if category_choice == "0":
            pass
        elif category_choice.isdigit() and 1 <= int(category_choice) <= len(CATEGORIES):
            item["category"] = CATEGORIES[int(category_choice) - 1]
        else:
            print("Invalid category. No changes saved.")
            return

    new_description = input(f'Description [{item["description"]}]: ').strip()
    if new_description:
        item["description"] = new_description

    new_amount = input(f'Amount [{item["amount"]:.2f}]: ').strip()
    if new_amount:
        try:
            amount = float(new_amount)
            if amount <= 0:
                raise ValueError
            item["amount"] = round(amount, 2)
        except ValueError:
            print("Invalid amount. No changes saved.")
            return

    if save_expenses(expenses):
        print("Expense updated successfully.")


def delete_expense(expenses):
    print("\n--- Delete Expense ---")
    if not expenses:
        print("There are no expenses to delete.")
        return
    display_expenses(expenses)
    try:
        expense_id = int(input("Enter the ID to delete: "))
    except ValueError:
        print("Please enter a valid numeric ID.")
        return

    item = find_expense(expenses, expense_id)
    if not item:
        print("Expense ID not found.")
        return

    confirm = input(f'Delete "{item["description"]}" ({item["amount"]:.2f})? (y/n): ')
    if confirm.lower() == "y":
        expenses.remove(item)
        if save_expenses(expenses):
            print("Expense deleted successfully.")
    else:
        print("Delete cancelled.")


def set_monthly_budget(budgets):
    print("\n--- Set Monthly Category Budget ---")
    month = input("Enter month (YYYY-MM): ").strip()
    try:
        datetime.strptime(month, "%Y-%m")
    except ValueError:
        print("Invalid month. Please use YYYY-MM (example: 2026-12).")
        return

    category = choose_category()
    amount = input_amount("Enter budget amount: ")
    budgets.setdefault(month, {})[category] = amount
    if save_budgets(budgets):
        print(f"{category} budget for {month} set to {amount:.2f}.")


def month_expenses(expenses, month):
    return [item for item in expenses if item["date"].startswith(month)]


def spending_summary(expenses):
    print("\n--- Spending Summary ---")
    month = input("Enter month (YYYY-MM), or press Enter for current month: ").strip()
    if not month:
        month = datetime.today().strftime("%Y-%m")
    try:
        datetime.strptime(month, "%Y-%m")
    except ValueError:
        print("Invalid month format.")
        return

    records = month_expenses(expenses, month)
    if not records:
        print(f"No expenses recorded for {month}.")
        return

    total = sum(item["amount"] for item in records)
    category_totals = defaultdict(float)
    for item in records:
        category_totals[item["category"]] += item["amount"]

    print(f"\nSummary for {month}")
    print(f"Total spending: {total:.2f}")
    print(f"Number of transactions: {len(records)}")
    print("\nCategory-wise spending:")
    for category, amount in sorted(category_totals.items()):
        print(f"  {category:<18} {amount:>10.2f}")
    print(f"Daily average: {total / max(1, len(set(x['date'] for x in records))):.2f}")


def check_budget(expenses, budgets):
    print("\n--- Monthly Budget Status ---")
    month = input("Enter month (YYYY-MM), or press Enter for current month: ").strip()
    if not month:
        month = datetime.today().strftime("%Y-%m")
    try:
        datetime.strptime(month, "%Y-%m")
    except ValueError:
        print("Invalid month format.")
        return

    monthly_budgets = budgets.get(month, {})
    if not monthly_budgets:
        print(f"No budgets are set for {month}.")
        return

    totals = defaultdict(float)
    for item in month_expenses(expenses, month):
        totals[item["category"]] += item["amount"]

    print(f"\nBudget status for {month}")
    for category, budget in sorted(monthly_budgets.items()):
        spent = totals[category]
        remaining = float(budget) - spent
        status = "OVER BUDGET" if remaining < 0 else "Within budget"
        print(f"{category:<18} Budget: {float(budget):>10.2f}  "
              f"Spent: {spent:>10.2f}  Remaining: {remaining:>10.2f}  [{status}]")


def search_and_filter(expenses):
    print("\n--- Search / Filter Expenses ---")
    keyword = input("Description keyword (Enter to skip): ").strip().lower()
    category = input("Category name (Enter to skip): ").strip().lower()
    month = input("Month YYYY-MM (Enter to skip): ").strip()

    if month:
        try:
            datetime.strptime(month, "%Y-%m")
        except ValueError:
            print("Invalid month format.")
            return

    results = []
    for item in expenses:
        if keyword and keyword not in item["description"].lower():
            continue
        if category and category != item["category"].lower():
            continue
        if month and not item["date"].startswith(month):
            continue
        results.append(item)

    display_expenses(results)
    print(f"Matching records: {len(results)}")


def show_menu():
    print("""
========== PERSONAL EXPENSE & BUDGET TRACKER ==========
1. Add expense
2. View all expenses
3. Edit expense
4. Delete expense
5. Set monthly category budget
6. View spending summary
7. Check budget status
8. Search / filter expenses
9. Exit
=======================================================
""")


def main():
    expenses = load_expenses()
    budgets = load_budgets()
    print("Welcome to Personal Expense & Budget Tracker!")

    while True:
        show_menu()
        choice = input("Enter your choice (1-9): ").strip()

        if choice == "1":
            add_expense(expenses)
        elif choice == "2":
            display_expenses(expenses)
        elif choice == "3":
            edit_expense(expenses)
        elif choice == "4":
            delete_expense(expenses)
        elif choice == "5":
            set_monthly_budget(budgets)
        elif choice == "6":
            spending_summary(expenses)
        elif choice == "7":
            check_budget(expenses, budgets)
        elif choice == "8":
            search_and_filter(expenses)
        elif choice == "9":
            print("Thank you for using the Expense Tracker. Goodbye!")
            break
        else:
            print("Invalid choice. Please select a number from 1 to 9.")


if __name__ == "__main__":
    main()
