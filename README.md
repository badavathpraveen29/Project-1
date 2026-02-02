# Expense Tracker (Flask + SQLite)

## Quick start
```bash
python -m venv venv
source venv/bin/activate
pip install flask flask_sqlalchemy
python app.py
```
- Add expenses with title, category, amount, and date.
- Filter by month and year.
- Summary includes total and a bar chart by category (Chart.js via CDN).
- SQLite database auto-created on first run.
