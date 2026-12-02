from datetime import date

from app import storage
from app.models import Todo, TodoCreate


class TodoNotFoundError(LookupError):
    def __init__(self, todo_id: int) -> None:
        super().__init__(f"Todo {todo_id} not found")


def is_overdue(todo: Todo, today: date) -> bool:
    return not todo.is_complete and todo.due_date is not None and todo.due_date < today


def _with_overdue(todo: Todo, today: date) -> Todo:
    return todo.model_copy(update={"is_overdue": is_overdue(todo, today)})


def list_todos(today: date, overdue_only: bool = False) -> list[Todo]:
    todos = [_with_overdue(todo, today) for todo in storage.list_todos()]
    if overdue_only:
        todos = [todo for todo in todos if todo.is_overdue]
    return sorted(
        todos,
        key=lambda todo: (todo.due_date is None, todo.due_date or date.max, todo.id),
    )


def create_todo(todo: TodoCreate, today: date) -> Todo:
    created = storage.add(todo.title, due_date=todo.due_date)
    return _with_overdue(created, today)


def complete_todo(todo_id: int, today: date) -> Todo:
    todo = storage.get(todo_id)
    if todo is None:
        raise TodoNotFoundError(todo_id)
    todo.is_complete = True
    todo.is_overdue = False
    updated = storage.update(todo)
    if updated is None:
        raise TodoNotFoundError(todo_id)
    return _with_overdue(updated, today)


def delete_todo(todo_id: int) -> None:
    if not storage.delete(todo_id):
        raise TodoNotFoundError(todo_id)
