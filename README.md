# Expense Tracker

A beginner-friendly Flask expense tracker with registration, login, a dashboard,
daily expense entry, category summaries, a seven-day chart and expense deletion.

## Project structure

- `app/__init__.py`: Flask application factory and extensions
- `app/app.py`: local application entry point
- `app/models.py`: SQLAlchemy User and Expense models
- `app/auth.py`: registration, login and logout routes
- `app/routes.py`: dashboard and expense routes
- `app/templates/`: HTML templates
- `app/static/`: CSS and JavaScript
- `tests/`: automated tests

## Run on Windows PowerShell

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m app.app
```

Open http://127.0.0.1:5000

## Run tests

```powershell
python -m pytest -v
```

The default SQLite database is created in the `instance/` directory.
For real deployment, set a strong `SECRET_KEY`, use HTTPS, add CSRF protection,
rate limiting and database migrations, and run behind a production WSGI server.
