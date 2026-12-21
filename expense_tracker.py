import sqlite3
import csv
from datetime import date, datetime

# DATABASE CONNECTION
conn = sqlite3.connect("expenses.db")
cursor = conn.cursor()

# CREATE DATABASE TABLE
cursor.execute("""
CREATE TABLE IF NOT EXISTS expenses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    amount REAL NOT NULL,
    category TEXT NOT NULL,
    description TEXT,
    expense_date TEXT NOT NULL
)
""")

conn.commit()


# ADD EXPENSE
def add_expense():

    try:
        amount = float(input("Enter amount: ₹"))

        if amount <= 0:
            print("Amount must be greater than zero!")
            return

        category = input("Enter category: ").strip()
        description = input("Enter description: ").strip()

        if not category:
            print("Category cannot be empty!")
            return

        today = date.today().isoformat()

        cursor.execute("""
        INSERT INTO expenses
        (amount, category, description, expense_date)
        VALUES (?, ?, ?, ?)
        """, (amount, category, description, today))

        conn.commit()

        print("Expense added successfully!")

    except ValueError:
        print("Please enter a valid amount!")


# VIEW EXPENSES
def view_expenses():

    cursor.execute("SELECT * FROM expenses ORDER BY id")
    records = cursor.fetchall()

    print("\n========== ALL EXPENSES ==========")

    if not records:
        print("No expenses found.")
        return

    for record in records:
        print("\nID:", record[0])
        print("Amount: ₹", record[1])
        print("Category:", record[2])
        print("Description:", record[3])
        print("Date:", record[4])


# EDIT EXPENSE
def edit_expense():

    try:
        expense_id = int(input("Enter expense ID: "))

        cursor.execute(
            "SELECT * FROM expenses WHERE id = ?",
            (expense_id,)
        )

        record = cursor.fetchone()

        if not record:
            print("Expense not found!")
            return

        amount = float(input("Enter new amount: ₹"))

        if amount <= 0:
            print("Invalid amount!")
            return

        category = input("Enter new category: ").strip()
        description = input("Enter new description: ").strip()

        if not category:
            print("Category cannot be empty!")
            return

        cursor.execute("""
        UPDATE expenses
        SET amount = ?, category = ?, description = ?
        WHERE id = ?
        """, (amount, category, description, expense_id))

        conn.commit()

        print("Expense updated successfully!")

    except ValueError:
        print("Invalid input!")


# DELETE EXPENSE
def delete_expense():

    try:
        expense_id = int(input("Enter expense ID: "))

        cursor.execute(
            "SELECT * FROM expenses WHERE id = ?",
            (expense_id,)
        )

        if not cursor.fetchone():
            print("Expense not found!")
            return

        cursor.execute(
            "DELETE FROM expenses WHERE id = ?",
            (expense_id,)
        )

        conn.commit()

        print("Expense deleted successfully!")

    except ValueError:
        print("Enter a valid ID!")


# TOTAL EXPENSES
def total_expenses():

    cursor.execute("SELECT SUM(amount) FROM expenses")
    total = cursor.fetchone()[0]

    print("\nTotal Expenses: ₹", round(total or 0, 2))


# MONTHLY REPORT
def monthly_report():

    month = input("Enter month (YYYY-MM): ").strip()

    try:
        datetime.strptime(month, "%Y-%m")
    except ValueError:
        print("Invalid format! Use YYYY-MM.")
        return

    cursor.execute("""
    SELECT SUM(amount)
    FROM expenses
    WHERE expense_date LIKE ?
    """, (month + "%",))

    total = cursor.fetchone()[0]

    print("\nMonthly Report:", month)
    print("Total Spending: ₹", round(total or 0, 2))


# CATEGORY REPORT
def category_report():

    cursor.execute("""
    SELECT category, SUM(amount)
    FROM expenses
    GROUP BY category
    ORDER BY SUM(amount) DESC
    """)

    records = cursor.fetchall()

    print("\n========== CATEGORY REPORT ==========")

    if not records:
        print("No expenses found.")
        return

    for category, total in records:
        print(f"{category}: ₹{total:.2f}")


# EXPORT CSV
def export_csv():

    cursor.execute("""
    SELECT id, amount, category, description, expense_date
    FROM expenses
    ORDER BY id
    """)

    records = cursor.fetchall()

    filename = "expenses_report.csv"

    with open(filename, "w", newline="", encoding="utf-8-sig") as file:

        writer = csv.writer(file)

        writer.writerow([
            "ID",
            "Amount",
            "Category",
            "Description",
            "Date"
        ])

        writer.writerows(records)

    print("\nCSV exported successfully!")
    print("Filename:", filename)


# MAIN MENU
while True:

    print("\n================================")
    print("     PERSONAL EXPENSE TRACKER")
    print("================================")

    print("1. Add Expense")
    print("2. View Expenses")
    print("3. Edit Expense")
    print("4. Delete Expense")
    print("5. Total Expenses")
    print("6. Monthly Report")
    print("7. Category Report")
    print("8. Export to CSV")
    print("9. Exit")

    choice = input("\nEnter your choice: ").strip()

    if choice == "1":
        add_expense()

    elif choice == "2":
        view_expenses()

    elif choice == "3":
        edit_expense()

    elif choice == "4":
        delete_expense()

    elif choice == "5":
        total_expenses()

    elif choice == "6":
        monthly_report()

    elif choice == "7":
        category_report()

    elif choice == "8":
        export_csv()

    elif choice == "9":
        print("Thank you for using Expense Tracker!")
        break

    else:
        print("Invalid choice! Try again.")


conn.close()