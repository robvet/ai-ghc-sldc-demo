# Spec-Driven AI-SDLC Demo Runbook

## 0. Pre-Demo Setup & Checkpoints

### Prerequisites
- Python 3.11 virtual environment ready:
  ```bash
  source .venv/bin/activate
  pytest
  python -m uvicorn app.main:app --app-dir src --host 127.0.0.1 --port 8010
  ```
- GitHub Copilot CLI installed and authenticated.
- VS Code open to this repository on a clean `main` branch.

### Branch Checkpoints (Safety Nets)
| Branch | State | When to use |
| --- | --- | --- |
| `main` | Untouched baseline To-Do app (no due dates, no Overdue view) | Start of demo |
| `step-1-plan` | Adds `specs/overdue-view/` (`spec.md`, `tasks.md`, flow diagram) | Safety net after Act 1 |
| `step-2-execute` | Implements Tasks 1–3 with full passing test suite | Fast-forward / safety net in Act 2 |

### Reset Before Demo
```bash
git checkout main
git status
```
---

## 1. Baseline: The "Before" App (`main`)

### 1. Start the app:
   ```bash
   python -m uvicorn app.main:app --app-dir src --host 127.0.0.1 --port 8010 --reload
   ```
### 2. Open `http://127.0.0.1:8010/` and show the minimal To-Do UI (title input, Add, Complete, Delete — no due dates and no Overdue view).
### 3. Open `.github/copilot-instructions.md` and point out that it contains **only** architecture, layer rules (`routes` → `service` → `storage`), conventions, and commands — **no SDLC rules yet**.
<br>
========================================================================
<br>
<br>

## 2. Act 1: From Intent to Reviewable Spec (`step-1-plan`)

### 2.0 Create Planning Branch:
```bash
git checkout -b step-1-plan
```

### 2.1 Append SDLC Rules to `.github/copilot-instructions.md`
- Add the spec-first / SDLC workflow rules as a single new section at the bottom of `.github/copilot-instructions.md`.

  ### Spec-Driven Workflow
- Write specs under `specs/<feature>/` (`spec.md` and `tasks.md`) before changing application code.

```
## Spec-Driven Workflow
- Write specs under `specs/<feature>/` (`spec.md` and `tasks.md`) before changing application code.
- Do not modify application code during planning or spec-writing tasks.
- Execute one task at a time from `tasks.md`; only change files listed for that task.
- Run `pytest` after each task and report exact pass/fail counts.
- Leave `src/app/main.py`, `/api/health`, and `tests/test_health.py` unchanged unless the spec explicitly calls for it.
```


### 2.2 Plan Mode — Shape the Enhancement
- Use Copilot **Plan Mode** to design the enhancement before writing code:
  - Optional calendar due dates (`YYYY-MM-DD`, default `null`, editable and clearable)
  - Server-side Overdue logic (`not is_complete` and `due_date < today` using an injectable server-local clock)
  - Server-computed `is_overdue` flag driving a red **Overdue** badge in the UI
  - **All / Overdue** view toggle (with optional live Overdue count)
  - Deterministic due-date sorting (earliest due date first, undated last, tie-break by ID)

### 2.3 Agent Mode — Generate the Spec Artifacts
- Switch to **Agent Mode** to write the documentation-only artifacts under `specs/overdue-view/`:
  - `specs/overdue-view/spec.md` (decisions, acceptance criteria, out-of-scope boundaries)
  - `specs/overdue-view/tasks.md` (3 ordered implementation tasks with explicit file lists and pytest names)
  - `specs/overdue-view/overdue-flow.svg` (request flow diagram)

### 2.4 Human Review & Commit (Approval Gate Before Code)
- Walk through `spec.md` and `tasks.md` with the audience — confirm scope boundaries, layer isolation, and test names **before** any application code is touched.
- Commit the spec artifacts on `step-1-plan`.

---

## 3. Act 2: Delegated Execution via Copilot CLI (`step-2-execute`)

Create the execution branch from `step-1-plan`:
```bash
git checkout -b step-2-execute
```

### 3.1 Execute Task 1 Live (Models, Storage, Service + Unit Tests)
- Run Copilot CLI in **Interactive / Manual Approval** mode against Task 1 in `specs/overdue-view/tasks.md`.
- Highlight the governance gates live:
  1. **File-edit diff approvals** — only the 4 Task 1 files (`models.py`, `storage.py`, `service.py`, `tests/test_service.py`) are modified.
  2. **Out-of-repo path gate** — `.venv/bin/python` resolves outside the repo; approve and remember for session.
  3. **Test-execution gate** — approve running `pytest`.
- **Key Demo Moment (`1 failed`):** Service tests pass, while `tests/test_routes.py::test_create_todo` fails because it asserts the old response shape without `due_date` and Task 1 respected its file-scope boundary. Ask Copilot CLI which test failed to prove **scope boundaries hold and tests—not the agent—decide when a task is done**.
- Commit Task 1:
  ```bash
  git add src tests
  git commit -m "Task 1: due-date model, storage, service logic, and sorting"
  ```

### 3.2 Execute Task 2 (API Routes & Clock Dependency)
- Prompt Copilot CLI to implement Task 2 (`src/app/routes.py`, `tests/test_routes.py`), fixing `test_create_todo` and adding `PATCH /api/todos/{id}/due-date`, `GET /api/todos?overdue=true`, and the overridable `get_today` dependency.
- Commit Task 2:
  ```bash
  git add src tests
  git commit -m "Task 2: overdue filter, due-date endpoint, and server-date dependency"
  ```

> **Time-Box / Fast-Forward Option:** Running Tasks 2 and 3 live takes ~7–8 minutes of CLI wait time. After Task 1's proof point, you can fast-forward by checking out the pre-built `step-2-execute` branch (`git checkout step-2-execute`) and moving directly to Section 4.

### 3.3 Execute Task 3 (UI, Overdue Badge, Sorting & README)
- Prompt Copilot CLI to implement Task 3 (`src/ux/index.html`, `src/ux/app.js`, `tests/test_routes.py`, `README.md`):
  - Optional due-date calendar input on the add form
  - Editable per-item due date + **Save** button
  - **All / Overdue** view buttons
  - Red **Overdue** badge (driven by server `is_overdue`, no date math duplicated in JS)
- Commit Task 3 (including `README.md`):
  ```bash
  git add src tests README.md
  git commit -m "Task 3: due-date UI, Overdue view, overdue badge, and README"
  ```

---

## 4. Verification, Live "After" Demo & Key Takeaways

### 4.1 Full Test Verification
```bash
.venv/bin/python -m pytest
```
Confirm the entire test suite passes (including the unchanged `tests/test_health.py`).

### 4.2 Live "After" UI Walkthrough
> **Browser Cache Note:** If switching branches while `uvicorn --reload` is running, reload the integrated browser tab via the **Reload (↻)** button or open a fresh tab (`http://127.0.0.1:8010/?v=2`) so stale `index.html`/`app.js` isn't cached.

1. Add a to-do with **yesterday's date** — confirm it sorts to the top and shows the red **Overdue** badge.
2. Add a to-do with **today's date** (not overdue) and one with **no date** (sorts last).
3. Click **Overdue** — confirm only yesterday's item appears.
4. Click **Complete** (or move its due date to tomorrow and click **Save**) — confirm it drops out and shows `"No overdue to-dos."`.

### 4.3 Closing Takeaway
- **Custom instructions** encode architecture and guardrails once.
- **Plan + Spec + Tasks** turn vague intent into a reviewable, versioned contract.
- **Gated CLI execution + automated tests** make AI-assisted delivery predictable, auditable, and verifiable.
