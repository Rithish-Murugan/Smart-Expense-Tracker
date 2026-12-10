import sqlite3
import os

# Connect to database
def connect_db():
    db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "expenses.db")
    return sqlite3.connect(db_path)

# Create database tables
def create_table():
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            type TEXT NOT NULL,
            amount REAL NOT NULL,
            category TEXT,
            description TEXT,
            date TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS budgets (
            id INTEGER PRIMARY KEY,
            amount REAL NOT NULL
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS savings (
            id INTEGER PRIMARY KEY,
            goal_amount REAL DEFAULT 0,
            daily_amount REAL DEFAULT 0,
            saved_amount REAL DEFAULT 0
        )
    """)

    conn.commit()
    conn.close()


# Save transaction
def add_transaction(t_type, amount, category, description, date):
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO transactions
        (type, amount, category, description, date)
        VALUES (?, ?, ?, ?, ?)
    """, (t_type, amount, category, description, date))

    conn.commit()
    conn.close()


# Get totals
def get_totals():
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT type, SUM(amount)
        FROM transactions
        GROUP BY type
    """)

    results = cursor.fetchall()
    conn.close()

    income = 0
    expense = 0

    for t_type, amount in results:
        if t_type == "Income":
            income = amount
        elif t_type == "Expense":
            expense = amount

    return income, expense


# Get all transactions
def get_transactions():
    
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, type, amount, category, description, date
        FROM transactions
        ORDER BY id DESC
    """)

    records = cursor.fetchall()
    conn.close()

    return records
def update_transaction(transaction_id, transaction_type, amount, category, description):
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute(
        """UPDATE transactions
           SET type = ?, amount = ?, category = ?, description = ?
           WHERE id = ?""",
        (transaction_type, amount, category, description, transaction_id)
    )

    conn.commit()
    conn.close()

def delete_transaction(transaction_id):
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM transactions WHERE id = ?",
        (transaction_id,)
    )

    conn.commit()
    conn.close()

# Save monthly budget
def save_budget(amount):
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT OR REPLACE INTO budgets (id, amount)
        VALUES (1, ?)
    """, (amount,))

    conn.commit()
    conn.close()


# Get saved budget
def get_budget():
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT amount FROM budgets WHERE id = 1
    """)

    result = cursor.fetchone()
    conn.close()

    if result:
        return result[0]

    return 0


create_table()
print("Database ready successfully!")

def set_daily_limit(limit):
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute(
        "CREATE TABLE IF NOT EXISTS daily_limit (id INTEGER PRIMARY KEY, amount REAL)"
    )

    cursor.execute("DELETE FROM daily_limit")
    cursor.execute(
        "INSERT INTO daily_limit (amount) VALUES (?)",
        (limit,)
    )

    conn.commit()
    conn.close()


def get_daily_limit():
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute(
        "CREATE TABLE IF NOT EXISTS daily_limit (id INTEGER PRIMARY KEY, amount REAL)"
    )

    cursor.execute("SELECT amount FROM daily_limit LIMIT 1")
    result = cursor.fetchone()

    conn.close()

    if result:
        return result[0]
    return 0










def create_bill_reminders_table():
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS bill_reminders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            bill_name TEXT NOT NULL,
            amount REAL NOT NULL,
            due_date TEXT NOT NULL,
            description TEXT,
            paid INTEGER DEFAULT 0
        )
    """)

    conn.commit()
    conn.close()


def add_bill_reminder(bill_name, amount, due_date, description=""):
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO bill_reminders (bill_name, amount, due_date, description)
        VALUES (?, ?, ?, ?)
    """, (bill_name, amount, due_date, description))

    conn.commit()
    conn.close()


def get_bill_reminders():
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, bill_name, amount, due_date, description, paid
        FROM bill_reminders
        ORDER BY due_date ASC
    """)

    reminders = cursor.fetchall()
    conn.close()
    return reminders


def mark_bill_paid(reminder_id):
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE bill_reminders
        SET paid = 1
        WHERE id = ?
    """, (reminder_id,))

    conn.commit()
    conn.close()


def delete_bill_reminder(reminder_id):
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM bill_reminders WHERE id = ?", (reminder_id,))

    conn.commit()
    conn.close()
    # Save savings plan
def save_savings_plan(goal_amount, daily_amount):
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT OR REPLACE INTO savings
        (id, goal_amount, daily_amount, saved_amount)
        VALUES (
            1,
            ?,
            ?,
            COALESCE((SELECT saved_amount FROM savings WHERE id = 1), 0)
        )
    """, (goal_amount, daily_amount))

    conn.commit()
    conn.close()


# Get savings plan
def get_savings_plan():
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT goal_amount, daily_amount, saved_amount
        FROM savings
        WHERE id = 1
    """)

    row = cursor.fetchone()
    conn.close()

    if row:
        return {
            "goal": row[0],
            "daily": row[1],
            "saved": row[2]
        }

    return {
        "goal": 0,
        "daily": 0,
        "saved": 0
    }


# Add saved amount
def add_saving(amount):
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE savings
        SET saved_amount = saved_amount + ?
        WHERE id = 1
    """, (amount,))

    conn.commit()
    conn.close()


create_bill_reminders_table()
