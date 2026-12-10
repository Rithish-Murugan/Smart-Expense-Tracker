from flask import Flask, render_template, request, redirect, url_for
from datetime import datetime
import database

app = Flask(__name__)

@app.route("/", methods=["GET", "POST"])
def home():
    if request.method == "POST":
        transaction_type = request.form.get("type")
        amount = float(request.form.get("amount", 0))
        category = request.form.get("category", "General").strip()
        description = request.form.get("description", "").strip()
        date = datetime.now().strftime("%Y-%m-%d")

        if transaction_type in ["Income", "Expense"] and amount > 0:
            if transaction_type == "Income":
                category = "General"

            database.add_transaction(
                transaction_type, amount, category, description, date
            )

        return redirect(url_for("home"))

    income, expense = database.get_totals()
    all_transactions = database.get_transactions()
    search_keyword = request.args.get("search", "").strip()
    transactions = all_transactions

    if search_keyword:
        keyword = search_keyword.casefold()
        transactions = [
            transaction for transaction in all_transactions
            if keyword in (
                f"{transaction[1]} {transaction[3] or ''} "
                f"{transaction[4] or ''} {transaction[5] or ''}"
            ).casefold()
        ]

    today = datetime.now().strftime("%Y-%m-%d")
    current_month = datetime.now().strftime("%Y-%m")
    monthly_budget = database.get_budget()
    daily_limit = database.get_daily_limit()

    monthly_expenses = sum(
        transaction[2]
        for transaction in all_transactions
        if transaction[1] == "Expense"
        and transaction[5].startswith(current_month)
    )
    daily_expenses = sum(
        transaction[2]
        for transaction in all_transactions
        if transaction[1] == "Expense"
        and transaction[5].startswith(today)
    )

    monthly_alert = monthly_budget > 0 and monthly_expenses >= monthly_budget
    daily_alert = daily_limit > 0 and daily_expenses >= daily_limit
    bill_reminders = database.get_bill_reminders()
    savings = database.get_savings_plan()

    if savings["goal"] > 0:
        savings_percent = (savings["saved"] / savings["goal"]) * 100
    else:
        savings_percent = 0

    if savings_percent > 100:
        savings_percent = 100

    bill_alerts = []

    for reminder in bill_reminders:
        if reminder[5] == 0:
            due_date = datetime.strptime(reminder[3], "%Y-%m-%d").date()
            days_left = (due_date - datetime.now().date()).days

            if days_left < 0:
                bill_alerts.append((reminder, "Overdue"))
            elif days_left == 0:
                bill_alerts.append((reminder, "Due today"))
            elif days_left <= 3:
                bill_alerts.append((reminder, f"Due in {days_left} days"))
    now = datetime.now()
    chart_months = []
    for back in range(5, -1, -1):
        year, month = divmod(now.year * 12 + now.month - 1 - back, 12)
        key = f"{year}-{month + 1:02d}"
        totals = {"label": datetime(year, month + 1, 1).strftime("%b")}
        for name, kind in (("income", "Income"), ("expense", "Expense")):
            totals[name] = sum(
                t[2] for t in all_transactions
                if t[1] == kind and t[5].startswith(key)
            )
        chart_months.append(totals)
    chart_max = max(max(m["income"], m["expense"]) for m in chart_months) or 1

    return render_template(
        "index.html",
        chart_months=chart_months,
        chart_max=chart_max,
        total_income=income,
        total_expenses=expense,
        balance=income - expense,
        transactions=transactions,
        search_keyword=search_keyword,
        monthly_budget=monthly_budget,
        daily_limit=daily_limit,
        monthly_expenses=monthly_expenses,
        daily_expenses=daily_expenses,
        monthly_alert=monthly_alert,
        daily_alert=daily_alert,
        bill_reminders=bill_reminders,
        bill_alerts=bill_alerts,
        savings=savings,
        savings_percent=savings_percent
    )

@app.route("/budget", methods=["POST"])
def save_monthly_budget():
    try:
        amount = float(request.form.get("amount", 0))
    except ValueError:
        return redirect(url_for("home"))

    if amount > 0:
        database.save_budget(amount)

    return redirect(url_for("home"))

@app.route("/daily-limit", methods=["POST"])
def save_daily_limit():
    try:
        amount = float(request.form.get("amount", 0))
    except ValueError:
        return redirect(url_for("home"))

    if amount > 0:
        database.set_daily_limit(amount)

    return redirect(url_for("home"))
@app.route("/savings", methods=["POST"])
def savings():
    goal = float(request.form["goal_amount"])
    daily = float(request.form["daily_amount"])

    if goal > 0 and daily > 0:
        database.save_savings_plan(goal, daily)

    return redirect(url_for("home"))


@app.route("/add-saving", methods=["POST"])
def add_saving():
    amount = float(request.form["saving_amount"])

    if amount > 0:
        database.add_saving(amount)

    return redirect(url_for("home"))

@app.route("/bill-reminders/add", methods=["POST"])
def add_bill_reminder():
    bill_name = request.form.get("bill_name", "").strip()
    due_date = request.form.get("due_date", "").strip()
    description = request.form.get("description", "").strip()

    try:
        amount = float(request.form.get("amount", 0))
        datetime.strptime(due_date, "%Y-%m-%d")
    except ValueError:
        return redirect(url_for("home"))

    if bill_name and amount > 0:
        database.add_bill_reminder(
            bill_name, amount, due_date, description
        )

    return redirect(url_for("home"))

@app.route("/bill-reminders/<int:reminder_id>/paid", methods=["POST"])
def mark_bill_reminder_paid(reminder_id):
    database.mark_bill_paid(reminder_id)
    return redirect(url_for("home"))

@app.route("/transactions/<int:transaction_id>/edit", methods=["POST"])
def edit_transaction(transaction_id):
    transaction_type = request.form.get("type")

    try:
        amount = float(request.form.get("amount", 0))
    except ValueError:
        return redirect(url_for("home"))

    category = request.form.get("category", "").strip()
    description = request.form.get("description", "").strip()

    if transaction_type in ["Income", "Expense"] and amount > 0:
        database.update_transaction(
            transaction_id, transaction_type, amount, category, description
        )

    return redirect(url_for("home", search=request.form.get("search", "")))

@app.route("/transactions/<int:transaction_id>/delete", methods=["POST"])
def delete_transaction(transaction_id):
    database.delete_transaction(transaction_id)
    return redirect(url_for("home", search=request.form.get("search", "")))

if __name__ == "__main__":
    app.run(debug=False)
