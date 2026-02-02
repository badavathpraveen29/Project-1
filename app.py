from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from collections import defaultdict

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///expenses.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SECRET_KEY"] = "change-this-secret"

db = SQLAlchemy(app)

class Expense(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    category = db.Column(db.String(100), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    date = db.Column(db.Date, nullable=False, default=datetime.utcnow)

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        category = request.form.get("category", "").strip() or "Other"
        amount = request.form.get("amount", "").strip()
        date = request.form.get("date", "").strip()
        if not title or not amount:
            flash("Title and amount are required", "error")
            return redirect(url_for("index"))
        try:
            amount = float(amount)
        except ValueError:
            flash("Amount must be a number", "error")
            return redirect(url_for("index"))
        d = datetime.strptime(date, "%Y-%m-%d").date() if date else datetime.utcnow().date()
        db.session.add(Expense(title=title, category=category, amount=amount, date=d))
        db.session.commit()
        flash("Expense added", "success")
        return redirect(url_for("index"))
    # filters
    month = request.args.get("month", "").strip()
    year = request.args.get("year", "").strip()
    q = Expense.query
    if year:
        q = q.filter(db.extract("year", Expense.date) == int(year))
    if month:
        q = q.filter(db.extract("month", Expense.date) == int(month))
    expenses = q.order_by(Expense.date.desc(), Expense.id.desc()).all()
    # summary
    total = sum(e.amount for e in expenses)
    by_cat = defaultdict(float)
    for e in expenses:
        by_cat[e.category] += e.amount
    # bar chart data
    labels = list(by_cat.keys())
    values = [round(by_cat[c], 2) for c in labels]
    return render_template("index.html", expenses=expenses, total=total, labels=labels, values=values, month=month, year=year)

@app.route("/delete/<int:eid>", methods=["POST"])
def delete(eid):
    e = Expense.query.get_or_404(eid)
    db.session.delete(e)
    db.session.commit()
    flash("Deleted", "info")
    return redirect(url_for("index"))

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)
