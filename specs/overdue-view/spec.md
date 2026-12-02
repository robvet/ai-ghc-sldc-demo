# Specification: Optional Due Dates & Overdue View

## Goal

Add optional calendar due dates (`YYYY-MM-DD`), server-determined overdue status, due-date sorting, and an **All / Overdue** view switcher to the To-Do Demo App. Overdue items display a red **Overdue** badge driven strictly by the server response, while preserving all existing UI behavior, in-memory storage, zero new dependencies, and clean `routes -> service -> storage` layer boundaries.

## Decisions

- **Overdue rule**: A to-do is overdue when it is **not completed** and its `due_date` is strictly **before today** (`not is_complete and due_date is not None and due_date < today`). Items due today and completed items are not overdue.
- **Sort order**: Both **All** and **Overdue** views sort by `due_date` ascending (earliest first), with undated items (`due_date is None`) last and ties broken by `id` ascending.
- **Past due dates on creation**: Allowed, so overdue items can be created directly during demos and tests.
- **Overdue API shape**: Query parameter on the existing list endpoint (`GET /api/todos?overdue=true`; default `overdue=false` returns all items).
- **Due date editing scope**: Creation only (`POST /api/todos`); due dates are not editable on existing to-dos.

## Behavior & Acceptance Criteria

### 1. Due Dates & Input Validation
- `Todo` includes `due_date: date | None = None` and `is_overdue: bool = False`.
- `TodoCreate` accepts an optional `due_date: date | None = None` in ISO calendar format (`YYYY-MM-DD`).
- Creating a to-do without `due_date` (or with `due_date: null`) succeeds with HTTP `201`, `due_date: null`, and `is_overdue: false`.
- Creating a to-do with a valid past, today, or future `YYYY-MM-DD` date succeeds with HTTP `201` and returns the stored `due_date` alongside the server-computed `is_overdue` flag.
- Invalid `due_date` inputs (malformed strings such as `"not-a-date"`, invalid calendar dates such as `"2026-02-30"`, empty strings `""`, or numeric timestamps) are rejected cleanly with HTTP `422` before reaching service/storage, leaving in-memory storage unchanged.

### 2. Server-Side Overdue Logic & Testable Date Handling
- Overdue status is computed exclusively on the server in `src/app/service.py`—never duplicated in JavaScript.
- **SDLC date rule**: All date-dependent functions in `src/app/service.py` accept `today: date` as an explicit parameter and **never** call `date.today()` inside `service.py`.
- `src/app/routes.py` supplies the current date (`today: date`) to service calls (e.g., via a small injectable `get_today()` helper/dependency so route tests can override the reference date deterministically).
- `is_overdue(todo: Todo, today: date) -> bool` returns `True` if and only if `not todo.is_complete and todo.due_date is not None and todo.due_date < today`.
- Completing an overdue to-do (`PATCH /api/todos/{id}/complete`) sets `is_complete = True` and returns `is_overdue = False`, removing it from the Overdue view.

### 3. Overdue Filtering & Sorting
- `GET /api/todos` (or `GET /api/todos?overdue=false`) returns all to-dos sorted by `(due_date is None, due_date or date.max, id)`.
- `GET /api/todos?overdue=true` returns only overdue to-dos (`is_overdue == True`), sorted by `(due_date, id)`.
- `src/app/storage.py` remains pure in-memory CRUD with no sorting or overdue business logic.

### 4. UI: Due-Date Input, View Switcher & Overdue Badge
- `#todo-form` includes an optional `<input id="todo-due-date" name="due_date" type="date">` alongside the title input. Blank inputs omit `due_date` or send `null`.
- A view switcher lets users toggle between **All** (`GET /api/todos`) and **Overdue** (`GET /api/todos?overdue=true`).
- Empty-state text reflects the active view (e.g., `"No to-dos yet."` for All, `"No overdue to-dos."` for Overdue).
- Each to-do item displays its `due_date` when set and renders a red **Overdue** badge if and only if `todo.is_overdue` is `true` from the server response.
- Existing UI features remain intact: tagline (`"Streamlining App Dev with Specs"`), light/dark `#theme-toggle`, Complete/Delete buttons, and `#result` error display.

## Architecture Diagram

![Overdue To-Dos Request Flow](architecture.png)

## Out of Scope

- Editing or clearing due dates on existing to-dos.
- Time-of-day deadlines, reminders, or per-user timezones.
- Persistent databases, authentication, or new third-party dependencies (`requirements.txt` remains unchanged).
- Changes to `src/app/main.py`, `/api/health`, `tests/test_health.py`, `config/production/`, or repository instruction files.
