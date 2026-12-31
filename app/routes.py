from datetime import date, timedelta
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from flask import Blueprint, render_template, request, redirect, url_for, flash, abort
from flask_login import login_required, current_user
from sqlalchemy import func
from . import db
from .models import Expense

main_bp = Blueprint("main", __name__)
CATEGORIES = ["Food", "Travel", "Shopping", "Bills", "Health",
              "Entertainment", "Education", "Other"]

@main_bp.get("/")
@login_required
def dashboard():
    today = date.today()
    month = request.args.get("month", today.strftime("%Y-%m"))
    try:
        year, mon = map(int, month.split("-"))
        month_start = date(year, mon, 1)
        month_end = date(year + (mon == 12), 1 if mon == 12 else mon + 1, 1)
    except (ValueError, TypeError):
        month = today.strftime("%Y-%m")
        month_start = today.replace(day=1)
        month_end = date(today.year + (today.month == 12),
                         1 if today.month == 12 else today.month + 1, 1)

    expenses = (Expense.query.filter_by(user_id=current_user.id)
                .filter(Expense.spent_on >= month_start,
                        Expense.spent_on < month_end)
                .order_by(Expense.spent_on.desc(), Expense.id.desc()).all())

    today_total = db.session.query(func.coalesce(func.sum(Expense.amount_paise), 0)).filter_by(
        user_id=current_user.id, spent_on=today).scalar()
    month_total = sum(e.amount_paise for e in expenses)
    all_total = db.session.query(func.coalesce(func.sum(Expense.amount_paise), 0)).filter_by(
        user_id=current_user.id).scalar()

    week = []
    for offset in range(6, -1, -1):
        day = today - timedelta(days=offset)
        amount = db.session.query(func.coalesce(func.sum(Expense.amount_paise), 0)).filter_by(
            user_id=current_user.id, spent_on=day).scalar()
        week.append({"label": day.strftime("%a"), "amount": amount})

    category_totals = {}
    for expense in expenses:
        category_totals[expense.category] = category_totals.get(expense.category, 0) + expense.amount_paise

    return render_template(
        "dashboard.html", expenses=expenses, categories=CATEGORIES,
        month=month, today_total=today_total, month_total=month_total,
        all_total=all_total, week=week,
        week_max=max([item["amount"] for item in week] + [1]),
        category_totals=sorted(category_totals.items(), key=lambda item: item[1], reverse=True)
    )

@main_bp.post("/expenses/add")
@login_required
def add_expense():
    title = request.form.get("title", "").strip()
    category = request.form.get("category", "")
    raw_amount = request.form.get("amount", "")
    raw_date = request.form.get("spent_on", "")

    try:
        amount = Decimal(raw_amount)
        spent_on = date.fromisoformat(raw_date)
        if not amount.is_finite() or amount <= 0 or amount > Decimal("10000000"):
            raise ValueError
        if category not in CATEGORIES or not title or len(title) > 100:
            raise ValueError
    except (InvalidOperation, ValueError):
        flash("Please enter a valid title, amount, date and category.", "error")
        return redirect(url_for("main.dashboard"))

    amount_paise = int((amount * 100).quantize(Decimal("1"), rounding=ROUND_HALF_UP))
    expense = Expense(title=title, category=category, amount_paise=amount_paise,
                      spent_on=spent_on, user_id=current_user.id)
    db.session.add(expense)
    db.session.commit()
    flash("Expense added.", "success")
    return redirect(url_for("main.dashboard", month=spent_on.strftime("%Y-%m")))

@main_bp.post("/expenses/<int:expense_id>/delete")
@login_required
def delete_expense(expense_id):
    expense = Expense.query.filter_by(id=expense_id, user_id=current_user.id).first()
    if expense is None:
        abort(404)
    db.session.delete(expense)
    db.session.commit()
    flash("Expense deleted.", "success")
    return redirect(url_for("main.dashboard"))
