from datetime import date

import pytest
from pydantic import ValidationError

from app import service
from app.models import Todo, TodoCreate

TODAY = date(2026, 3, 15)


def test_list_todos_starts_empty():
    assert service.list_todos(today=TODAY) == []


def test_create_todo():
    todo = service.create_todo(TodoCreate(title="Demo task"), today=TODAY)

    assert todo.model_dump() == {
        "id": 1,
        "title": "Demo task",
        "is_complete": False,
        "due_date": None,
        "is_overdue": False,
    }
    assert service.list_todos(today=TODAY) == [todo]


def test_list_todos():
    first = service.create_todo(TodoCreate(title="First"), today=TODAY)
    second = service.create_todo(TodoCreate(title="Second"), today=TODAY)

    assert service.list_todos(today=TODAY) == [first, second]
    assert first.id != second.id


def test_complete_todo():
    todo = service.create_todo(TodoCreate(title="Finish demo"), today=TODAY)

    completed = service.complete_todo(todo.id, today=TODAY)

    assert completed.model_dump() == {
        "id": todo.id,
        "title": todo.title,
        "is_complete": True,
        "due_date": None,
        "is_overdue": False,
    }
    assert service.list_todos(today=TODAY) == [completed]


def test_complete_todo_is_idempotent():
    todo = service.create_todo(TodoCreate(title="Finish once"), today=TODAY)
    completed = service.complete_todo(todo.id, today=TODAY)

    assert service.complete_todo(todo.id, today=TODAY) == completed


def test_complete_unknown_todo():
    with pytest.raises(service.TodoNotFoundError, match="Todo 999 not found"):
        service.complete_todo(999, today=TODAY)


def test_delete_todo():
    todo = service.create_todo(TodoCreate(title="Remove me"), today=TODAY)
    remaining = service.create_todo(TodoCreate(title="Keep me"), today=TODAY)

    service.delete_todo(todo.id)

    assert service.list_todos(today=TODAY) == [remaining]


def test_delete_unknown_todo():
    with pytest.raises(service.TodoNotFoundError, match="Todo 999 not found"):
        service.delete_todo(999)


def test_deleted_todo_cannot_be_completed():
    todo = service.create_todo(TodoCreate(title="Remove me"), today=TODAY)
    service.delete_todo(todo.id)

    with pytest.raises(service.TodoNotFoundError):
        service.complete_todo(todo.id, today=TODAY)


def test_deleted_ids_are_not_reused():
    first = service.create_todo(TodoCreate(title="First"), today=TODAY)
    service.delete_todo(first.id)
    second = service.create_todo(TodoCreate(title="Second"), today=TODAY)

    assert second.id != first.id


def test_create_todo_with_due_date():
    past = service.create_todo(
        TodoCreate(title="Past", due_date="2026-03-14"), today=TODAY
    )
    due_today = service.create_todo(
        TodoCreate(title="Today", due_date="2026-03-15"), today=TODAY
    )
    future = service.create_todo(
        TodoCreate(title="Future", due_date="2026-03-16"), today=TODAY
    )

    assert past.due_date == date(2026, 3, 14)
    assert past.is_overdue is True
    assert due_today.due_date == date(2026, 3, 15)
    assert due_today.is_overdue is False
    assert future.due_date == date(2026, 3, 16)
    assert future.is_overdue is False


@pytest.mark.parametrize("bad_date", ["not-a-date", "2026-02-30", "", 12345])
def test_todo_create_rejects_invalid_due_date(bad_date):
    with pytest.raises(ValidationError):
        TodoCreate(title="Bad date", due_date=bad_date)


def test_is_overdue_rules():
    past_incomplete = Todo(
        id=1, title="Past", is_complete=False, due_date=date(2026, 3, 14)
    )
    due_today = Todo(
        id=2, title="Today", is_complete=False, due_date=date(2026, 3, 15)
    )
    future = Todo(
        id=3, title="Future", is_complete=False, due_date=date(2026, 3, 16)
    )
    undated = Todo(id=4, title="Undated", is_complete=False, due_date=None)
    past_completed = Todo(
        id=5, title="Done", is_complete=True, due_date=date(2026, 3, 10)
    )

    assert service.is_overdue(past_incomplete, today=TODAY) is True
    assert service.is_overdue(due_today, today=TODAY) is False
    assert service.is_overdue(future, today=TODAY) is False
    assert service.is_overdue(undated, today=TODAY) is False
    assert service.is_overdue(past_completed, today=TODAY) is False


def test_complete_overdue_todo_clears_overdue():
    todo = service.create_todo(
        TodoCreate(title="Late task", due_date=date(2026, 3, 10)), today=TODAY
    )
    assert todo.is_overdue is True

    completed = service.complete_todo(todo.id, today=TODAY)

    assert completed.is_complete is True
    assert completed.is_overdue is False


def test_list_todos_overdue_only():
    past = service.create_todo(
        TodoCreate(title="Past", due_date=date(2026, 3, 10)), today=TODAY
    )
    completed_past = service.create_todo(
        TodoCreate(title="Completed past", due_date=date(2026, 3, 11)), today=TODAY
    )
    service.complete_todo(completed_past.id, today=TODAY)
    service.create_todo(
        TodoCreate(title="Today", due_date=date(2026, 3, 15)), today=TODAY
    )
    service.create_todo(
        TodoCreate(title="Future", due_date=date(2026, 3, 20)), today=TODAY
    )
    service.create_todo(TodoCreate(title="Undated"), today=TODAY)

    assert service.list_todos(today=TODAY, overdue_only=True) == [past]


def test_list_todos_sorted_by_due_date_nulls_last():
    undated_first = service.create_todo(TodoCreate(title="Undated 1"), today=TODAY)
    future = service.create_todo(
        TodoCreate(title="Future", due_date=date(2026, 3, 20)), today=TODAY
    )
    tie_first = service.create_todo(
        TodoCreate(title="Tie 1", due_date=date(2026, 3, 12)), today=TODAY
    )
    earliest = service.create_todo(
        TodoCreate(title="Earliest", due_date=date(2026, 3, 10)), today=TODAY
    )
    undated_second = service.create_todo(TodoCreate(title="Undated 2"), today=TODAY)
    tie_second = service.create_todo(
        TodoCreate(title="Tie 2", due_date=date(2026, 3, 12)), today=TODAY
    )

    assert service.list_todos(today=TODAY) == [
        earliest,
        tie_first,
        tie_second,
        future,
        undated_first,
        undated_second,
    ]
    assert service.list_todos(today=TODAY, overdue_only=True) == [
        earliest,
        tie_first,
        tie_second,
    ]
