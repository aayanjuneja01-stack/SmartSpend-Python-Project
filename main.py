import datetime
import os

EXPENSES_FILE = "expenses.txt"
BUDGET_FILE = "budgets.txt"
CATEGORIES = ("Food", "Transport", "Academic", "Entertainment", "Utilities", "Other")


# --- Activity 6: Simple Class for Expense ---
class Expense:
    def __init__(self, expense_id, expense_date, expense_category, amount, description):
        self.exp_id = expense_id
        self.date = expense_date
        self.category = expense_category
        self.amount = float(amount)
        self.note = description


# --- F1: Create & Load Files (Sahil Swain - S26CSEU2716) ---
import os

EXPENSES_FILE = "expenses.txt"

def start_files():

    if not os.path.exists(EXPENSES_FILE):

        with open(EXPENSES_FILE, "w") as f:

            f.write("E201|2026-10-14|Academic|900.0|Engineering Books\n")

            f.write("E202|2026-10-17|Food|350.0|College Lunch\n")

            f.write("E203|2026-10-21|Travel|650.0|Metro Expenses\n")

            f.write("E204|2026-10-25|Entertainment|500.0|Movie Tickets\n")

            f.write("E205|2026-10-28|Stationery|180.0|Notebook and Pens\n")


def get_all_expenses():

    records = []

    if not os.path.isfile(EXPENSES_FILE):
        return records

    with open(EXPENSES_FILE, "r") as file:

        for record in file:

            record = record.strip()

            if not record:
                continue

            details = record.split("|")

            expense = Expense(
                details[0],
                details[1],
                details[2],
                float(details[3]),
                details[4]
            )

            records.append(expense)

    return records


def get_all_budgets():
    budget_dict = {}
    if not os.path.exists(BUDGET_FILE):
        return budget_dict

    f = open(BUDGET_FILE, "r")
    for line in f:
        line = line.strip()
        if line != "":
            parts = line.split("|")
            budget_dict[parts[0]] = float(parts[1])
    f.close()
    return budget_dict


# --- F2: Check Inputs & Add Expense (Nakul Sharma - S26CSEU2528) ---
import datetime
import math


def get_date():
    while True:
        d = input("Enter date (YYYY-MM-DD) or press Enter for today: ").strip()
        if d == "":
            return str(datetime.date.today())
        try:
            # Return the parsed date so "2026-1-5" is saved as "2026-01-05"
            return datetime.datetime.strptime(d, "%Y-%m-%d").strftime("%Y-%m-%d")
        except ValueError:
            print("Wrong format! Use YYYY-MM-DD (example: 2026-11-29).")


def get_category():
    print("\nCategories:")
    for i, name in enumerate(CATEGORIES, start=1):
        print(i, ".", name)

    while True:
        choice = input(f"Pick category number (1-{len(CATEGORIES)}): ").strip()
        if choice.isdigit() and 1 <= int(choice) <= len(CATEGORIES):
            return CATEGORIES[int(choice) - 1]
        print(f"Invalid choice! Enter 1 to {len(CATEGORIES)}.")


def get_amount(message):
    while True:
        try:
            amt = float(input(message))
        except ValueError:
            print("Please type a number only.")
            continue
        # float() accepts "nan" and "inf", so check for those too
        if math.isfinite(amt) and amt > 0:
            return round(amt, 2)
        print("Amount must be a number greater than 0.")


def get_next_id():
    """Next ID based on the highest ID in the file, not the line count,
    so IDs stay unique even if expenses were deleted."""
    highest = 100
    try:
        with open(EXPENSES_FILE, "r") as f:
            for line in f:
                exp_id = line.split("|")[0].strip()
                if exp_id.startswith("E") and exp_id[1:].isdigit():
                    highest = max(highest, int(exp_id[1:]))
    except FileNotFoundError:
        pass
    return "E" + str(highest + 1)


def add_expense():
    date = get_date()
    cat = get_category()
    amt = get_amount("Enter amount (Rs.): ")
    # "|" is the field separator in the file, so remove it from the note
    note = input("Enter short note: ").strip().replace("|", "/")
    if note == "":
        note = "General"

    new_id = get_next_id()

    with open(EXPENSES_FILE, "a") as f:
        f.write(f"{new_id}|{date}|{cat}|{amt}|{note}\n")

    print(f"Saved! Added Rs. {amt} in {cat} (ID: {new_id})")


# --- F3: Budget Limits & Warnings (Sahibjeet Singh - S26CSEU2503) ---
import datetime
import os


def change_budget():
    budgets = get_all_budgets()
    cat = get_category()
    new_limit = get_amount(f"Enter new monthly budget for {cat}: ")
    budgets[cat] = new_limit

    # Write to a temp file first, then swap it in. If the program crashes
    # mid-write, the old budget file is still intact.
    temp_file = BUDGET_FILE + ".tmp"
    with open(temp_file, "w") as f:
        for c, limit in budgets.items():
            f.write(f"{c}|{limit}\n")
    os.replace(temp_file, BUDGET_FILE)

    print(f"Updated {cat} budget to Rs. {new_limit}")


def check_budgets(month=None):
    # month looks like "2026-12"; default is the current month
    if month is None:
        month = datetime.date.today().strftime("%Y-%m")

    expenses = get_all_expenses()
    budgets = get_all_budgets()

    print(f"\nBudget status for {month}")
    print(f"\n{'Category':<15} | {'Spent':<11} | {'Budget':<11} | {'Used %':>7} | Status")
    print("-" * 66)

    for cat in CATEGORIES:
        spent = 0.0
        for e in expenses:
            if e.category == cat and e.date.startswith(month):
                spent += e.amount

        limit = budgets.get(cat, 0)
        if limit <= 0:
            print(f"{cat:<15} | Rs.{spent:<8.1f} | {'not set':<11} | {'-':>7} | No budget")
            continue

        percent = round((spent / limit) * 100, 1)

        if percent > 100:
            status = "OVERSPENT!"
        elif percent >= 80:
            status = "WARNING (>=80%)"
        else:
            status = "Safe"

        print(f"{cat:<15} | Rs.{spent:<8.1f} | Rs.{limit:<8.1f} | {percent:>6}% | {status}")

# --- F4: Spending Forecast & Health Score (Aayan Juneja - S26CSEU2744) ---
def show_summary():
    expenses = get_all_expenses()
    budgets = get_all_budgets()

    if len(expenses) == 0:
        print("No expenses found. Add an expense first!")
        return

    total_spent = 0.0
    for e in expenses:
        total_spent = total_spent + e.amount

    total_budget = 0.0
    for c in budgets:
        total_budget = total_budget + budgets[c]

    # Find highest spending category
    top_cat = ""
    top_amt = 0.0
    for cat in CATEGORIES:
        cat_sum = 0.0
        for e in expenses:
            if e.category == cat:
                cat_sum = cat_sum + e.amount
        if cat_sum > top_amt:
            top_amt = cat_sum
            top_cat = cat

    # Count unique days spent
    unique_days = []
    for e in expenses:
        if e.date not in unique_days:
            unique_days.append(e.date)

    days = len(unique_days)
    daily_avg = round(total_spent / days, 2)
    monthly_est = round(daily_avg * 30, 2)

    # Simple 0 to 100 Health Score
    used_percent = (total_spent / total_budget) * 100
    score = round(100 - used_percent, 1)
    if score < 0:
        score = 0.0

    print("\n==========================================")
    print("         SMARTSPEND SUMMARY REPORT        ")
    print("==========================================")
    print("Total Spent       : Rs.", total_spent)
    print("Total Budget      : Rs.", total_budget)
    print("Daily Average     : Rs.", daily_avg, "per day")
    print("30-Day Estimate   : Rs.", monthly_est)
    print("Top Category      :", top_cat, "(Rs.", top_amt, ")")
    print("Health Score      :", score, "/ 100")
    print("==========================================")


# --- F5: View Table, Save Report & Menu (Dev Karan - S26CSEU2770) ---
def show_all_expenses():
    expenses = get_all_expenses()

    if not expenses:
        print("\nNo expenses found!")
        return

    print("\n" + "=" * 75)
    print("                 ALL EXPENSE RECORDS")
    print("=" * 75)

    print(f"{'ID':<6} {'Date':<12} {'Category':<16} {'Amount (Rs.)':<15} {'Note'}")
    print("-" * 75)

    for expense in expenses:
        print(
            f"{expense.exp_id:<6} "
            f"{expense.date:<12} "
            f"{expense.category:<16} "
            f"{expense.amount:<15.2f} "
            f"{expense.note}"
        )

    print("=" * 75)
    print(f"Total expenses displayed: {len(expenses)}")

def save_report_file():
    expenses = get_all_expenses()

    total = sum(expense.amount for expense in expenses)

    with open("summary.txt", "w") as file:
        file.write("=" * 40 + "\n")
        file.write("       SMARTSPEND AUDIT REPORT\n")
        file.write("=" * 40 + "\n\n")

        file.write(f"Total Entries : {len(expenses)}\n")
        file.write(f"Total Spent   : Rs. {total:.2f}\n")

        if expenses:
            file.write("\nEXPENSE SUMMARY\n")
            file.write("-" * 40 + "\n")

            for expense in expenses:
                file.write(
                    f"ID: {expense.exp_id} | "
                    f"Date: {expense.date} | "
                    f"Category: {expense.category} | "
                    f"Amount: Rs. {expense.amount:.2f}\n"
                )
        else:
            file.write("\nNo expenses recorded yet.\n")

        file.write("\n" + "=" * 40 + "\n")

    print("\nReport successfully saved to summary.txt")

def main():
    start_files()
    while True:
        print("\n=== SMARTSPEND MENU ===")
        print("1. Add Expense")
        print("2. View All Expenses")
        print("3. Check Budget Warnings")
        print("4. Update Category Budget")
        print("5. Spending Forecast & Health Score")
        print("6. Save Summary File")
        print("7. Exit")

        choice = input("Enter choice (1-7): ").strip()

        if choice == "1":
            add_expense()
        elif choice == "2":
            show_all_expenses()
        elif choice == "3":
            check_budgets()
        elif choice == "4":
            change_budget()
        elif choice == "5":
            show_summary()
        elif choice == "6":
            save_report_file()
        elif choice == "7":
            print("Goodbye!")
            break
        else:
            print("Invalid choice! Pick 1 to 7.")


main()
