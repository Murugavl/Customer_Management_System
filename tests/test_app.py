import os

os.environ["FLASK_ENV"] = "testing"

import app as app_module
from utils import validate_amount


class Cursor:
    def __init__(self):
        self.skip_value = None

    def sort(self, *args):
        del args
        return self

    def skip(self, value):
        self.skip_value = value
        return self

    def limit(self, value):
        del value
        return []


def test_validate_amount_rejects_non_finite_values():
    assert validate_amount("10.50")
    assert not validate_amount("-1")
    assert not validate_amount("nan")
    assert not validate_amount("inf")
    assert not validate_amount("-inf")


def test_protected_route_requires_login():
    app_module.app.config.update(TESTING=True, WTF_CSRF_ENABLED=False)
    client = app_module.app.test_client()

    response = client.get("/view_all_customers")

    assert response.status_code == 302
    assert "/login" in response.headers["Location"]


def test_logout_requires_post():
    app_module.app.config.update(TESTING=True, WTF_CSRF_ENABLED=False)
    client = app_module.app.test_client()

    with client.session_transaction() as session:
        session["username"] = "test-user"

    assert client.get("/logout").status_code == 405
    response = client.post("/logout")
    assert response.status_code == 302


def test_pagination_normalizes_negative_page(monkeypatch):
    app_module.app.config.update(TESTING=True, WTF_CSRF_ENABLED=False)
    cursor = Cursor()

    class Collection:
        def count_documents(self, query):
            del query
            return 21

        def find(self, query):
            del query
            return cursor

    monkeypatch.setattr(app_module, "collection", Collection())
    client = app_module.app.test_client()

    with client.session_transaction() as session:
        session["username"] = "test-user"

    response = client.get("/view_all_customers?page=-5")

    assert response.status_code == 200
    assert cursor.skip_value == 0


def test_payment_update_is_atomic(monkeypatch):
    app_module.app.config.update(TESTING=True, WTF_CSRF_ENABLED=False)
    captured = {}

    class UpdateResult:
        matched_count = 1

    class Collection:
        def find_one(self, query):
            del query
            return {
                "Id": "CUST001",
                "Name": "Test Customer",
                "Amount_Received": 100.0,
                "Balance_Amount": 50.0,
            }

        def update_one(self, query, update):
            captured["query"] = query
            captured["update"] = update
            return UpdateResult()

    monkeypatch.setattr(app_module, "collection", Collection())
    client = app_module.app.test_client()

    with client.session_transaction() as session:
        session["username"] = "test-user"

    response = client.post(
        "/update_amount/CUST001",
        data={"new_amount": "25.50"},
    )

    assert response.status_code == 302
    assert captured["query"] == {
        "Id": "CUST001",
        "Balance_Amount": {"$gte": 25.50},
    }
    assert captured["update"]["$inc"] == {
        "Amount_Received": 25.50,
        "Balance_Amount": -25.50,
    }
