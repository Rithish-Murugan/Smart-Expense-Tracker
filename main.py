import tkinter as tk
from tkinter import simpledialog, messagebox
from tkinter import ttk
import database
from datetime import datetime

database.create_table()

root = tk.Tk()
root.title("Smart Expense Tracker")
root.geometry("650x600")
root.configure(bg="lightblue")

# Heading
heading = tk.Label(
    root,
    text="SMART EXPENSE TRACKER",
    font=("Arial", 20, "bold"),
    bg="lightblue"
)
heading.pack(pady=25)

welcome = tk.Label(
    root,
    text="Manage your income and expenses easily!",
    font=("Arial", 12),
    bg="lightblue"
)
welcome.pack(pady=5)

# Total labels
income_label = tk.Label(
    root, text="Total Income: ₹0",
    font=("Arial", 14), bg="lightblue"
)
income_label.pack(pady=10)

expense_label = tk.Label(
    root, text="Total Expenses: ₹0",
    font=("Arial", 14), bg="lightblue"
)
expense_label.pack(pady=10)

balance_label = tk.Label(
    root, text="Balance: ₹0",
    font=("Arial", 16, "bold"), bg="lightblue"
)
balance_label.pack(pady=10)


# Update balance
def update_balance():
    income, expense = database.get_totals()

    balance = income - expense

    income_label.config(
        text=f"Total Income: ₹{income:.2f}"
    )

    expense_label.config(
        text=f"Total Expenses: ₹{expense:.2f}"
    )

    balance_label.config(
        text=f"Balance: ₹{balance:.2f}"
    )


# Add income
def add_income():
    amount = simpledialog.askfloat(
        "Add Income",
        "Enter income amount (₹):",
        parent=root,
        minvalue=0.01
    )

    if amount is not None:
        date = datetime.now().strftime("%Y-%m-%d")

        database.add_transaction(
            "Income", amount, "General", "", date
        )

        update_balance()
        messagebox.showinfo("Success", "Income saved!")


# Add expense
def add_expense():
    amount = simpledialog.askfloat(
        "Add Expense",
        "Enter expense amount (₹):",
        parent=root,
        minvalue=0.01
    )

    if amount is None:
        return

    category = simpledialog.askstring(
        "Expense Category",
        "Enter category:\nFood, Transport, Shopping,\nEducation, Medical, Other",
        parent=root
    )

    if category is None or not category.strip():
        messagebox.showwarning(
            "Missing Category",
            "Please enter a category."
        )
        return

    date = datetime.now().strftime("%Y-%m-%d")

    database.add_transaction(
        "Expense", amount, category.strip().title(), "", date
    )
    # Automatic monthly budget alert
budget = database.get_budget()

if budget > 0:
    current_month = datetime.now().strftime("%Y-%m")
    records = database.get_transactions()

    monthly_expenses = sum(
        record[2]
        for record in records
        if record[1] == "Expense"
        and record[5].startswith(current_month)
    )

    if monthly_expenses >= budget:
        messagebox.showwarning(
            "Budget Alert",
            f"Your monthly expenses are ₹{monthly_expenses:.2f}.\n"
            f"Your budget is ₹{budget:.2f}.\n"
            "You have reached or exceeded your budget!"
        )
# Daily expense limit alert
daily_limit = database.get_daily_limit()

if daily_limit > 0:
        today = datetime.now().strftime("%Y-%m-%d")
        records = database.get_transactions()

        today_expenses = sum(
            record[2]
            for record in records
            if record[1] == "Expense"
            and record[5].startswith(today)
        )

        if today_expenses >= daily_limit:
            messagebox.showwarning(
                "Daily Expense Alert",
                f"Today's expenses are ₹{today_expenses:.2f}.\n"
                f"Your daily limit is ₹{daily_limit:.2f}.\n"
                "You have reached or exceeded your daily expense limit!"
            )
        messagebox.showinfo("Success", "Expense saved successfully!")
        update_balance()
        messagebox.showinfo("Success", "Expense saved!")

# View transaction history
def view_transactions():
    history_window = tk.Toplevel(root)
    history_window.title("Transaction History")
    history_window.geometry("750x350")

    heading = tk.Label(
        history_window,
        text="TRANSACTION HISTORY",
        font=("Arial", 16, "bold")
    )
    heading.pack(pady=10)

    columns = ("ID", "Type", "Amount", "Category", "Description", "Date")

    table = ttk.Treeview(
        history_window,
        columns=columns,
        show="headings"
    )

    for column in columns:
        table.heading(column, text=column)
        table.column(column, width=110)

    table.pack(fill="both", expand=True)

    records = database.get_transactions()

    for record in records:
        table.insert("", "end", values=record)
        
    def edit_selected_transaction():
        selected = table.selection()

        if not selected:
            messagebox.showwarning(
                "Edit Transaction",
                "Please select a transaction first."
            )
            return

        item = table.item(selected[0])
        values = item["values"]

        transaction_id = values[0]
        transaction_type = values[1]
        amount = values[2]
        category = values[3]
        description = values[4]

        edit_window = tk.Toplevel(history_window)
        edit_window.title("Edit Transaction")
        edit_window.geometry("400x350")

        tk.Label(edit_window, text="Type").pack(pady=5)
        type_entry = tk.Entry(edit_window)
        type_entry.insert(0, transaction_type)
        type_entry.pack()

        tk.Label(edit_window, text="Amount").pack(pady=5)
        amount_entry = tk.Entry(edit_window)
        amount_entry.insert(0, amount)
        amount_entry.pack()

        tk.Label(edit_window, text="Category").pack(pady=5)
        category_entry = tk.Entry(edit_window)
        category_entry.insert(0, category)
        category_entry.pack()

        tk.Label(edit_window, text="Description").pack(pady=5)
        description_entry = tk.Entry(edit_window)
        description_entry.insert(0, description)
        description_entry.pack()

        def save_changes():
            database.update_transaction(
                transaction_id,
                type_entry.get(),
                float(amount_entry.get()),
                category_entry.get(),
                description_entry.get()
            )

            messagebox.showinfo(
                "Success",
                "Transaction updated successfully!"
            )

            edit_window.destroy()
            history_window.destroy()
            view_transactions()

        tk.Button(
            edit_window,
            text="Save Changes",
            command=save_changes
        ).pack(pady=20)
    def delete_selected_transaction():
        selected = table.selection()

        if not selected:
            messagebox.showwarning(
                "Delete Transaction",
                "Please select a transaction first."
            )
            return

        item = table.item(selected[0])
        transaction_id = item["values"][0]

        confirm = messagebox.askyesno(
            "Confirm Delete",
            "Are you sure you want to delete this transaction?"
        )

        if confirm:
            database.delete_transaction(transaction_id)
            messagebox.showinfo(
                "Success",
                "Transaction deleted successfully!"
            )
            history_window.destroy()
            view_transactions()

    tk.Button(
        history_window,
        text="Delete Selected Transaction",
        command=delete_selected_transaction
    ).pack(pady=10)
    tk.Button(
        history_window,
        text="Edit Selected Transaction",
        command=edit_selected_transaction
    ).pack(pady=5)
    
def search_transactions():
    search_window = tk.Toplevel(root)
    search_window.title("Search Transactions")
    search_window.geometry("600x400")

    tk.Label(
        search_window,
        text="Enter category or description:",
        font=("Arial", 12)
    ).pack(pady=10)

    search_entry = tk.Entry(search_window, width=35)
    search_entry.pack(pady=5)

    columns = ("ID", "Type", "Amount", "Category", "Description", "Date")

    tree = ttk.Treeview(
        search_window,
        columns=columns,
        show="headings"
    )

    for column in columns:
        tree.heading(column, text=column)

    tree.pack(fill="both", expand=True, padx=10, pady=10)

    
def search():
        keyword = search_entry.get().lower()

        for item in tree.get_children():
            tree.delete(item)

        for record in database.get_transactions():
            if keyword in str(record[3]).lower() or keyword in str(record[4]).lower():
                tree.insert("", "end", values=record)
                tk.Button(
                    search_window,
                    text="Search",
                    command=search
                    ).pack(pady=5)
def set_daily_expense_limit():
    limit = simpledialog.askfloat(
        "Daily Expense Limit",
        "Enter your daily expense limit:"
    )

    if limit is not None and limit > 0:
        database.set_daily_limit(limit)
        messagebox.showinfo(
            "Success",
            f"Daily expense limit set to ₹{limit:.2f}"
        )  

def set_monthly_budget():
    budget = database.get_budget()

    if budget <= 0:
        messagebox.showinfo(
            "Monthly Budget",
            "No budget has been saved yet."
        )
        return

    current_month = datetime.now().strftime("%Y-%m")
    records = database.get_transactions()

    monthly_expenses = sum(
        record[2]
        for record in records
        if record[1] == "Expense"
        and record[5].startswith(current_month)
    )

    remaining = budget - monthly_expenses

    messagebox.showinfo(
        "Monthly Budget Details",
        f"Saved Budget: ₹{budget:.2f}\n"
        f"Monthly Expenses: ₹{monthly_expenses:.2f}\n"
        f"Remaining Budget: ₹{remaining:.2f}"
    )
def add_bill_reminder():
    bill_name = simpledialog.askstring(
        "Bill Reminder",
        "Enter the bill name:",
        parent=root
    )

    if bill_name is None or not bill_name.strip():
        return

    amount = simpledialog.askfloat(
        "Bill Amount",
        "Enter the bill amount (₹):",
        parent=root,
        minvalue=0.01
    )

    if amount is None:
        return

    due_date = simpledialog.askstring(
        "Due Date",
        "Enter due date as YYYY-MM-DD:",
        parent=root
    )

    if due_date is None:
        return

    try:
        datetime.strptime(due_date, "%Y-%m-%d")
    except ValueError:
        messagebox.showwarning(
            "Invalid Date",
            "Please enter the date in YYYY-MM-DD format."
        )
        return

    description = simpledialog.askstring(
        "Description",
        "Enter a short description (optional):",
        parent=root
    )

    database.add_bill_reminder(
        bill_name.strip(), amount, due_date, description or ""
    )

    messagebox.showinfo(
        "Saved",
        "Bill reminder saved successfully!"
    )


def view_bill_reminders():
    reminders_window = tk.Toplevel(root)
    reminders_window.title("Bill Payment Reminders")
    reminders_window.geometry("800x400")

    tk.Label(
        reminders_window,
        text="BILL PAYMENT REMINDERS",
        font=("Arial", 16, "bold")
    ).pack(pady=10)

    columns = ("ID", "Bill Name", "Amount", "Due Date", "Description", "Status")
    table = ttk.Treeview(
        reminders_window,
        columns=columns,
        show="headings"
    )

    for column in columns:
        table.heading(column, text=column)
        table.column(column, width=120)

    table.pack(fill="both", expand=True, padx=10, pady=10)

    reminders = database.get_bill_reminders()

    for reminder in reminders:
        status = "Paid" if reminder[5] == 1 else "Unpaid"
        table.insert(
            "",
            "end",
            values=(
                reminder[0],
                reminder[1],
                f"₹{reminder[2]:.2f}",
                reminder[3],
                reminder[4],
                status
            )
        )

    def mark_selected_bill_paid():
        selected = table.selection()

        if not selected:
            messagebox.showwarning(
                "Mark Bill as Paid",
                "Please select a bill first.",
                parent=reminders_window
            )
            return

        values = table.item(selected[0], "values")

        if values[5] == "Paid":
            messagebox.showinfo(
                "Bill Status",
                "This bill is already marked as paid.",
                parent=reminders_window
            )
            return

        database.mark_bill_paid(values[0])
        reminders_window.destroy()
        view_bill_reminders()
    def delete_selected_bill():
        selected = table.selection()

        if not selected:
            messagebox.showwarning(
                "Delete Bill",
                "Please select a bill first.",
                parent=reminders_window
            )
            return

        values = table.item(selected[0], "values")

        confirm = messagebox.askyesno(
            "Confirm Delete",
            "Are you sure you want to delete this bill reminder?",
            parent=reminders_window
        )

        if confirm:
            database.delete_bill_reminder(values[0])
            reminders_window.destroy()
            view_bill_reminders()

    tk.Button(
        reminders_window,
        text="Mark Selected as Paid",
        command=mark_selected_bill_paid
    ).pack(pady=5)
    tk.Button(
        reminders_window,
        text="Delete Selected Bill",
        command=delete_selected_bill
    ).pack(pady=5)

    if not reminders:
        messagebox.showinfo(
            "Bill Reminders",
            "No bill reminders have been saved yet.",
            parent=reminders_window
        )


def check_bill_due_alert():
    today = datetime.now().date()
    reminders = database.get_bill_reminders()
    due_soon = []

    for reminder in reminders:
        if reminder[5] == 0:
            due_date = datetime.strptime(
                reminder[3], "%Y-%m-%d"
            ).date()
            days_left = (due_date - today).days

            if days_left <= 3:
                due_soon.append((reminder, days_left))

    if due_soon:
        alert_text = ""

        for reminder, days_left in due_soon:
            if days_left < 0:
                due_status = f"OVERDUE by {-days_left} day(s)"
            elif days_left == 0:
                due_status = "DUE TODAY"
            else:
                due_status = f"Due in {days_left} day(s)"

            alert_text += (
                f"{reminder[1]} — ₹{reminder[2]:.2f} — "
                f"{reminder[3]} ({due_status})\n"
            )

        messagebox.showwarning(
            "Bill Payment Reminder",
            alert_text,
            parent=root
        )


# Buttons
income_button = tk.Button(
    root,
    text="Add Income",
    font=("Arial", 12, "bold"),
    width=20,
    command=add_income
)
income_button.pack(pady=12)

expense_button = tk.Button(
    root,
    text="Add Expense",
    font=("Arial", 12, "bold"),
    width=20,
    command=add_expense
)
expense_button.pack(pady=12)
bill_button = tk.Button(
    root,
    text="Add Bill Reminder",
    font=("Arial", 12, "bold"),
    width=20,
    command=add_bill_reminder
)
bill_button.pack(pady=12)

view_bills_button = tk.Button(
    root,
    text="View Bill Reminders",
    font=("Arial", 12, "bold"),
    width=20,
    command=view_bill_reminders
)
view_bills_button.pack(pady=12)

# View Transactions button
history_button = tk.Button(
    root,
    text="View Transactions",
    font=("Arial", 12, "bold"),
    width=20,
    command=view_transactions
)
history_button.pack(pady=12)
daily_limit_button = tk.Button(
    root,
    text="Set Daily Expense Limit",
    font=("Arial", 12, "bold"),
    width=20,
    command=set_daily_expense_limit
)
daily_limit_button.pack(pady=12)
search_button = tk.Button(
    root,
    text="Search Transactions",
    font=("Arial", 12, "bold"),
    width=20,
    command=search_transactions
)
search_button.pack(pady=12)
# Monthly Budget button
budget_button = tk.Button(
    root,
    text="Set Monthly Budget",
    font=("Arial", 12, "bold"),
    width=20,
    command=set_monthly_budget
)
budget_button.pack(pady=12)
def change_monthly_budget():
    current_budget = database.get_budget()

    new_budget = simpledialog.askfloat(
        "Change Monthly Budget",
        "Enter your new monthly budget:",
        initialvalue=current_budget
    )

    if new_budget is not None and new_budget > 0:
        database.save_budget(new_budget)
        messagebox.showinfo(
            "Success",
            f"Monthly budget changed to ₹{new_budget:.2f}"
        )


change_budget_button = tk.Button(
    root,
    text="Change Monthly Budget",
    font=("Arial", 12, "bold"),
    width=20,
    command=change_monthly_budget
)
change_budget_button.pack(pady=12)

update_balance()

check_bill_due_alert()

root.mainloop()
