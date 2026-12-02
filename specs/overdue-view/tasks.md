# Tasks: Optional Due Dates & Overdue View

> **SDLC Guardrails (apply to all tasks)**
> - Date logic in `src/app/service.py` takes `today: date` as a parameter. Never call `date.today()` inside service functions.
> - Keep `src/app/main.py`, `/api/health`, `tests/test_health.py`, `config/production/`, `requirements.txt`, and instruction files unchanged.
> - Preserve layer boundaries (`routes -> service -> storage`) and type hints on all functions.

---

## Task 1: Models, Storage, and Service Overdue & Sorting Logic

**Files to change**
- `src/app/models.py`
- `src/app/storage.py`
- `src/app/service.py`
- `tests/test_service.py`

**Acceptance criteria**
- `Todo` has `due_date: date | None = None` and `is_overdue: bool = False`.
- `TodoCreate` accepts optional `due_date: date | None = None` with strict `YYYY-MM-DD` validation (rejecting malformed strings, invalid calendar dates like `"2026-02-30"`, empty strings, and numeric timestamps).
- `storage.add(title: str, due_date: date | None = None) -> Todo` stores and returns `due_date` without adding business logic to `storage.py`.
- `service.is_overdue(todo: Todo, today: date) -> bool` returns `True` only when `not todo.is_complete and todo.due_date is not None and todo.due_date < today`.
- `service.list_todos(today: date, overdue_only: bool = False)`, `service.create_todo(todo: TodoCreate, today: date)`, and `service.complete_todo(todo_id: int, today: date)` compute `is_overdue` using the explicit `today` parameter (never calling `date.today()` in `service.py`).
- `service.list_todos` sorts both All and Overdue results by `due_date` ascending, undated items last, ties broken by `id` ascending.

**Pytest tests that prove it is done** (`pytest tests/test_service.py`)
- Updated existing tests confirming default `due_date: None` and `is_overdue: False`.
- `test_create_todo_with_due_date` (past, today, and future dates set `due_date` and `is_overdue` accurately for a fixed `today`).
- `test_is_overdue_rules` (past incomplete = `True`; due today = `False`; future = `False`; no due date = `False`; past completed = `False`).
- `test_complete_overdue_todo_clears_overdue` (completing a past-due item returns `is_complete=True, is_overdue=False`).
- `test_list_todos_overdue_only` (returns only overdue items).
- `test_list_todos_sorted_by_due_date_nulls_last` (earliest first, ties broken by `id`, undated items last in All view; earliest first in Overdue view).

---

## Task 2: API Filtering, Date Injection, and Validation

**Files to change**
- `src/app/routes.py`
- `tests/test_routes.py`

**Acceptance criteria**
- `src/app/routes.py` provides `today: date` to `service` calls via a testable dependency/helper (e.g., `Depends(get_today)` returning `date.today()`), keeping `routes.py` calling `service` only.
- `GET /api/todos` accepts `overdue: bool = False` and delegates to `service.list_todos(today=today, overdue_only=overdue)`.
- `POST /api/todos` accepts optional `due_date`, allows past dates, and rejects invalid `due_date` inputs with HTTP `422` without corrupting storage.
- `PATCH /api/todos/{id}/complete` returns `is_overdue: false` for a completed past-due item and excludes it from `GET /api/todos?overdue=true`.
- `/api/health` remains untouched.

**Pytest tests that prove it is done** (`pytest tests/test_routes.py tests/test_health.py`)
- Updated existing route tests confirming `due_date` and `is_overdue` in JSON responses.
- `test_create_todo_with_valid_due_date` (past and future `YYYY-MM-DD` return `201` with server-computed `is_overdue`).
- `test_create_todo_rejects_invalid_due_date` (parametrized over `"not-a-date"`, `"2026-02-30"`, `""`, `12345` -> HTTP `422` and storage remains empty).
- `test_list_todos_sorted_by_due_date` (All view returns dated items earliest-first, undated items last).
- `test_list_overdue_todos` (`GET /api/todos?overdue=true` with overridden `today` returns only incomplete past-due items sorted by `due_date`).
- `test_complete_overdue_todo_removes_from_overdue_view` (`PATCH /api/todos/{id}/complete` returns `is_overdue: false` and item no longer appears in `GET /api/todos?overdue=true`).
- Existing `tests/test_health.py` passes unchanged.

---

## Task 3: UI Due-Date Input, All/Overdue View Switcher, and Overdue Badge

**Files to change**
- `src/ux/index.html`
- `src/ux/app.js`
- `tests/test_routes.py` (static UI assertions)

**Acceptance criteria**
- `#todo-form` includes an optional `<input id="todo-due-date" name="due_date" type="date">` and sends `due_date` (or `null`/omitted when blank) on `POST /api/todos`.
- UI provides **All** and **Overdue** view buttons that fetch `/api/todos` and `/api/todos?overdue=true` respectively, with view-appropriate empty states.
- Each list item displays its `due_date` when present and shows a red **Overdue** badge solely when `todo.is_overdue` is `true` (no client-side date comparison in `app.js`).
- Existing tagline (`"Streamlining App Dev with Specs"`), light/dark `#theme-toggle`, Complete/Delete actions, and `#result` error display continue working in both views.

**Pytest tests that prove it is done** (`pytest`)
- Updated `test_static_ui` verifying `#todo-due-date`, All/Overdue view controls, Overdue badge styling, tagline, `#theme-toggle`, `#todo-form`, and `#todo-list`.
- Updated `test_static_javascript` verifying `/api/todos?overdue=true` and `is_overdue` usage (and no duplicated client-side date math).
- Full `pytest` suite passes with zero failures.
