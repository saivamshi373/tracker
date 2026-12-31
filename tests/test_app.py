import pytest
from app import create_app, db
from app.models import User, Expense
from datetime import date

@pytest.fixture()
def app(tmp_path):
    app = create_app({
        "TESTING": True,
        "SECRET_KEY": "test-secret",
        "SQLALCHEMY_DATABASE_URI": f"sqlite:///{tmp_path / 'test.db'}",
        "WTF_CSRF_ENABLED": False,
    })
    yield app
    with app.app_context():
        db.drop_all()

@pytest.fixture()
def client(app):
    return app.test_client()

def register_and_login(client):
    client.post("/register", data={
        "username": "vamshi",
        "email": "vamshi@example.com",
        "password": "strongpass123",
        "confirm_password": "strongpass123",
    }, follow_redirects=True)

def test_register_and_dashboard(client):
    response = client.post("/register", data={
        "username": "vamshi",
        "email": "vamshi@example.com",
        "password": "strongpass123",
        "confirm_password": "strongpass123",
    }, follow_redirects=True)
    assert response.status_code == 200
    assert b"Your expenses" in response.data

def test_add_and_delete_expense(client, app):
    register_and_login(client)
    response = client.post("/expenses/add", data={
        "title": "Lunch",
        "amount": "250.50",
        "category": "Food",
        "spent_on": date.today().isoformat(),
    }, follow_redirects=True)
    assert response.status_code == 200
    with app.app_context():
        expense = Expense.query.one()
        assert expense.title == "Lunch"
        expense_id = expense.id
    response = client.post(f"/expenses/{expense_id}/delete", follow_redirects=True)
    assert response.status_code == 200
    with app.app_context():
        assert Expense.query.count() == 0

def test_dashboard_requires_login(client):
    response = client.get("/")
    assert response.status_code in (302, 401)

def test_user_cannot_delete_another_users_expense(client, app):
    register_and_login(client)
    with app.app_context():
        other = User(username="other", email="other@example.com")
        other.set_password("strongpass123")
        db.session.add(other)
        db.session.flush()
        expense = Expense(title="Other expense", category="Food",
                          amount_paise=10000, spent_on=date.today(),
                          user_id=other.id)
        db.session.add(expense)
        db.session.commit()
        expense_id = expense.id
    response = client.post(f"/expenses/{expense_id}/delete")
    assert response.status_code == 404
