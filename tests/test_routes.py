from datetime import date

import pytest
from fastapi.testclient import TestClient

from app import routes
from app.main import app

TODAY = date(2026, 3, 15)


@pytest.fixture
def client():
    if hasattr(routes, "get_today"):
        app.dependency_overrides[routes.get_today] = lambda: TODAY
    try:
        with TestClient(app) as client:
            yield client
    finally:
        app.dependency_overrides.clear()


def test_list_todos_starts_empty(client):
    response = client.get("/api/todos")

    assert response.status_code == 200
    assert response.json() == []


def test_create_todo(client):
    response = client.post("/api/todos", json={"title": "Demo task"})

    assert response.status_code == 201
    assert response.json() == {
        "id": 1,
        "title": "Demo task",
        "is_complete": False,
        "due_date": None,
        "is_overdue": False,
    }


def test_create_todo_with_valid_due_date(client):
    past = client.post(
        "/api/todos", json={"title": "Past task", "due_date": "2026-03-10"}
    )
    future = client.post(
        "/api/todos", json={"title": "Future task", "due_date": "2026-03-20"}
    )

    assert past.status_code == 201
    assert past.json() == {
        "id": 1,
        "title": "Past task",
        "is_complete": False,
        "due_date": "2026-03-10",
        "is_overdue": True,
    }
    assert future.status_code == 201
    assert future.json() == {
        "id": 2,
        "title": "Future task",
        "is_complete": False,
        "due_date": "2026-03-20",
        "is_overdue": False,
    }


@pytest.mark.parametrize("bad_date", ["not-a-date", "2026-02-30", "", 12345])
def test_create_todo_rejects_invalid_due_date(client, bad_date):
    response = client.post(
        "/api/todos", json={"title": "Bad date", "due_date": bad_date}
    )

    assert response.status_code == 422
    assert client.get("/api/todos").json() == []


def test_list_todos(client):
    first = client.post("/api/todos", json={"title": "First"}).json()
    second = client.post("/api/todos", json={"title": "Second"}).json()

    response = client.get("/api/todos")

    assert response.status_code == 200
    assert response.json() == [first, second]


def test_list_todos_sorted_by_due_date(client):
    undated = client.post("/api/todos", json={"title": "Undated"}).json()
    later = client.post(
        "/api/todos", json={"title": "Later", "due_date": "2026-03-20"}
    ).json()
    earliest = client.post(
        "/api/todos", json={"title": "Earliest", "due_date": "2026-03-10"}
    ).json()

    response = client.get("/api/todos")

    assert response.status_code == 200
    assert response.json() == [earliest, later, undated]


def test_list_overdue_todos(client):
    later_overdue = client.post(
        "/api/todos", json={"title": "Later overdue", "due_date": "2026-03-14"}
    ).json()
    earliest_overdue = client.post(
        "/api/todos", json={"title": "Earliest overdue", "due_date": "2026-03-10"}
    ).json()
    completed_overdue = client.post(
        "/api/todos", json={"title": "Done overdue", "due_date": "2026-03-09"}
    ).json()
    client.patch(f"/api/todos/{completed_overdue['id']}/complete")
    client.post("/api/todos", json={"title": "Due today", "due_date": "2026-03-15"})
    client.post("/api/todos", json={"title": "Future", "due_date": "2026-03-20"})
    client.post("/api/todos", json={"title": "Undated"})

    response = client.get("/api/todos?overdue=true")

    assert response.status_code == 200
    assert response.json() == [earliest_overdue, later_overdue]


def test_create_todo_requires_title(client):
    response = client.post("/api/todos", json={})

    assert response.status_code == 422
    assert client.get("/api/todos").json() == []


def test_complete_todo(client):
    todo = client.post("/api/todos", json={"title": "Finish demo"}).json()

    response = client.patch(f"/api/todos/{todo['id']}/complete")

    assert response.status_code == 200
    assert response.json() == {**todo, "is_complete": True, "is_overdue": False}
    assert client.get("/api/todos").json() == [response.json()]


def test_complete_overdue_todo_removes_from_overdue_view(client):
    todo = client.post(
        "/api/todos", json={"title": "Past due", "due_date": "2026-03-10"}
    ).json()
    assert todo["is_overdue"] is True

    response = client.patch(f"/api/todos/{todo['id']}/complete")

    assert response.status_code == 200
    assert response.json()["is_complete"] is True
    assert response.json()["is_overdue"] is False
    assert client.get("/api/todos?overdue=true").json() == []


def test_complete_todo_is_idempotent(client):
    todo = client.post("/api/todos", json={"title": "Finish once"}).json()
    first = client.patch(f"/api/todos/{todo['id']}/complete")

    response = client.patch(f"/api/todos/{todo['id']}/complete")

    assert response.status_code == 200
    assert response.json() == first.json()


def test_complete_unknown_todo(client):
    response = client.patch("/api/todos/999/complete")

    assert response.status_code == 404
    assert response.json() == {"detail": "Todo 999 not found"}


def test_delete_todo(client):
    todo = client.post("/api/todos", json={"title": "Remove me"}).json()
    remaining = client.post("/api/todos", json={"title": "Keep me"}).json()

    response = client.delete(f"/api/todos/{todo['id']}")

    assert response.status_code == 204
    assert response.content == b""
    assert client.get("/api/todos").json() == [remaining]


def test_delete_unknown_todo(client):
    response = client.delete("/api/todos/999")

    assert response.status_code == 404
    assert response.json() == {"detail": "Todo 999 not found"}


def test_delete_already_deleted_todo(client):
    todo = client.post("/api/todos", json={"title": "Remove once"}).json()
    client.delete(f"/api/todos/{todo['id']}")

    response = client.delete(f"/api/todos/{todo['id']}")

    assert response.status_code == 404


def test_static_ui(client):
    response = client.get("/")

    assert response.status_code == 200
    assert "To-Do Demo App" in response.text
    assert "Streamlining App Dev with Specs" in response.text
    assert 'id="theme-toggle"' in response.text
    assert 'id="todo-form"' in response.text
    assert 'id="todo-due-date"' in response.text
    assert 'type="date"' in response.text
    assert 'id="view-all"' in response.text
    assert 'id="view-overdue"' in response.text
    assert ".overdue-badge" in response.text
    assert 'id="todo-list"' in response.text


def test_static_javascript(client):
    response = client.get("/app.js")

    assert response.status_code == 200
    assert "/api/todos" in response.text
    assert "/api/todos?overdue=true" in response.text
    assert "is_overdue" in response.text
    assert "due_date" in response.text
    assert "new Date" not in response.text
    assert "Date.now" not in response.text
