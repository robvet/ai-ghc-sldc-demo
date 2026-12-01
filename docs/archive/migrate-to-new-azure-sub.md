# Spec-Driven AI-SDLC Demo Cookbook & Change Log

A chronological record of every review, enhancement decision, documentation update, and operational fix completed during this session—structured as a reusable cookbook for future demo apps.

---

## 1. Repository Custom Instructions Baseline (`.github/copilot-instructions.md`)

**Description**
Verified how `.github/copilot-instructions.md` acts as the repository-wide baseline contract for GitHub Copilot and why SDLC workflow rules are intentionally omitted from `main` so they can be introduced as a single clean diff in Act 1.

**Technically What Was Done**
- Inspected `.github/copilot-instructions.md` and validated it against the actual `src/` and `tests/` layout (`main.py`, `routes.py`, `service.py`, `storage.py`, `models.py`, `src/ux/`, `tests/`).
- Confirmed Copilot automatically appends `.github/copilot-instructions.md` to prompt instructions for every chat and agent request in the repository (supplementing, not replacing, built-in system instructions).
- Established the pattern: keep architecture, layer boundaries (`routes` → `service` → `storage`), conventions, and run/test commands in the baseline file on `main`; add SDLC/spec-first rules on the planning branch.

---

## 2. Git Branch Checkpoint Architecture (`main` → `step-1-plan` → `step-2-execute`)

**Description**
Audited the repository's branch strategy to confirm that `main` remains an untouched baseline while each demo stage lives on a stacked branch—emulating a real developer workflow and providing live-demo safety nets.

**Technically What Was Done**
- Ran `git branch -a`, `git status -sb`, and `git log --all --graph --oneline --decorate`.
- Mapped the three checkpoint branches:
  - `main` (`077dc7f`): untouched baseline To-Do app.
  - `step-1-plan` (`167eedf`): branched from `main`; adds `specs/overdue-view/` before any application code changes.
  - `step-2-execute` (`4d2e17d` → `7c55342`): branched from `step-1-plan`; implements Tasks 1, 2, and 3 across separate commits.
- Switched the working tree back to `main` and verified clean baseline state.

---

## 3. Audit of Existing Demo Enhancement (Due Dates & Overdue View)

**Description**
Reviewed the existing feature specification and implementation on `step-2-execute` to understand what the demo currently delivers and where it could be made more visually compelling.

**Technically What Was Done**
- Reviewed `specs/overdue-view/spec.md`, `specs/overdue-view/tasks.md`, `src/app/models.py`, `src/app/service.py`, `src/app/routes.py`, `src/ux/index.html`, and `src/ux/app.js`.
- Verified the current feature architecture:
  - **Models:** `DueDate` (`YYYY-MM-DD` validated via Pydantic `BeforeValidator`), optional `due_date` on `Todo` and `TodoCreate`, and `TodoDueDateUpdate`.
  - **Service:** `list_overdue_todos(today: date)` filtering `not is_complete and due_date is not None and due_date < today` with no internal clock calls.
  - **Routes:** `POST /api/todos`, `PATCH /api/todos/{id}/due-date`, and `GET /api/todos?overdue=true` backed by an overridable FastAPI `Depends(get_today)` clock dependency.
  - **UI:** Optional creation date picker, per-item editable date + **Save** button, and **All / Overdue** view toggle buttons.

---

## 4. Locked Feature Enhancement Upgrade (Overdue Badge & Due-Date Sorting)

**Description**
Evaluated alternative demo enhancements (Task Dependencies, Focus Queue WIP limit, Smart Quick-Add, Server-Side Undo) and refined the Due Dates & Overdue View feature so it provides immediate visual payoff on stage while keeping scope tight for a live CLI build.

**Technically What Was Done**
- Locked the target enhancement scope (to be applied to `step-1-plan` and `step-2-execute` while keeping `main` untouched):
  - **Server-computed `is_overdue: bool`:** Derived on the server using the existing `today` dependency so JavaScript never duplicates date logic.
  - **Red Overdue Badge:** Rendered on overdue items in the UI (also aligning the implementation with the demo script's *"Confirm it appears in red"* verification step).
  - **Due-Date Sorting:** Deterministic sort in `service.py`—earliest due date first, undated items last, tie-break by ID (replacing the prior *"Preserve insertion order"* rule in `spec.md`).
  - **Optional Overdue Tab Count:** Live count display on the Overdue view button (e.g., `Overdue (2)`).
  - **Retained Controls:** Calendar date input (`type="date"`), per-item editable date + **Save** button, and **All / Overdue** toggles.

---

## 5. Live App Verification & VS Code Integrated Browser Cache Fix

**Description**
Investigated why the running To-Do app appeared unresponsive after switching from `step-2-execute` back to `main`, verified the baseline app end-to-end, and documented the browser-cache workaround for live demos.

**Technically What Was Done**
- Inspected the running `uvicorn` server on port `8010` via `lsof -i :8010 -n -P` and `curl -s http://127.0.0.1:8010/api/todos` / `GET /` / `GET /app.js`.
- Confirmed the backend was serving `main` (`Test1`–`Test3` without `due_date`), while VS Code's integrated browser had cached `step-2-execute`'s HTML/JS—causing broken UI interactions.
- Ran `.venv/bin/python -m pytest -q` on `main` (23 passed) and verified create/delete flows in a fresh integrated browser tab at `http://127.0.0.1:8010/`.
- Documented the VS Code browser reload workaround: **⌘⇧R** is intercepted by VS Code, so use the address-bar **Reload (↻)** icon, a cache-busting query string (`/?v=2`), or a fresh browser tab after switching branches.

---

## 6. Demo Script Audit (`docs/spec-driven-enhancement.md`)

**Description**
Reviewed the existing screenshot-based demo notes in `docs/spec-driven-enhancement.md` to identify what worked well, catch script/code mismatches, and eliminate stage-pacing bottlenecks.

**Technically What Was Done**
- Inspected `docs/spec-driven-enhancement.md` and its Step 2 screenshots (`2.1`–`2.3`).
- Identified key strengths to preserve:
  - Task 1's `67 passed, 1 failed` moment (`tests/test_routes.py::test_create_todo`) proving that file-scope boundaries hold and automated tests—not the agent—decide when work is done.
  - Visible human-in-the-loop approval gates (file diffs, `.venv` out-of-repo symlink path gate, shell-command gate).
- Identified issues to correct:
  - Outline ordering (`1.2 Write the spec files` preceded `1.3 Plan Mode` and `1.4 Agent Mode`; `2.0 Install CLI` belonged in prerequisites).
  - Copy-paste errors in `2.2` and `2.3` referencing "Task #1", repeated `.venv` path-gate instructions in `2.2`, and `git add src tests` omitting `README.md` in Task 3.
  - Missing red overdue styling in the implementation despite Step `2.3` instructing to confirm it.
  - ~11+ minutes of cumulative CLI wait time across Tasks 1–3 (`3m 21s` + `4m 28s` + `~3m`), motivating a fast-forward checkpoint after Task 1.

---

## 7. Gold Demo Runbook Created (`docs/spec-driven-instructions.md`)

**Description**
Created a streamlined, presentation-ready demo runbook in `docs/spec-driven-instructions.md` organized into clear phases with explicit human review/approval gates and time-boxing guidance.

**Technically What Was Done**
- Authored `docs/spec-driven-instructions.md` with five structured sections:
  - **0. Pre-Demo Setup & Checkpoints:** Prerequisites, branch safety-net table (`main`, `step-1-plan`, `step-2-execute`), and reset commands.
  - **1. Baseline (`main`):** Starting `uvicorn`, showing the minimal "before" UI, and inspecting the architecture-only `.github/copilot-instructions.md`.
  - **2. Act 1 (`step-1-plan`):** Appending SDLC rules (clean `git diff`), Plan Mode design, Agent Mode spec generation (`spec.md`, `tasks.md`, `overdue-flow.svg`), and a human approval gate before writing code.
  - **3. Act 2 (`step-2-execute`):** Running Task 1 live in Copilot CLI (approval gates + `1 failed` scope proof), Tasks 2–3 (with `README.md` staged in Task 3), and a time-box fast-forward callout (`git checkout step-2-execute`).
  - **4. Verification, Live "After" Demo & Key Takeaways:** Full `pytest` run, browser cache reload note, 4-step live UI walkthrough, and closing message.

---

## 8. Git Push Rejection, Rebase & VS Code Workspace Recovery

**Description**
Resolved a `non-fast-forward` `git push` failure on `main` without data loss, and diagnosed why VS Code temporarily lost its open workspace folder immediately afterward.

**Technically What Was Done**
- Ran `git fetch origin`, `git log --left-right --oneline main...origin/main`, and `git show --stat` on both diverged commits:
  - Local `b08de58` (`Demo Plan WIP`): added `docs/spec-driven-enhancement.md`, `docs/spec-driven-instructions.md`, and `.DS_Store`.
  - Remote `fa9632d` (`added workspace`): renamed `ai-sdlc-demo.workspace.code-workspace` → `ai-sdlc-demo-start.code-workspace`.
- Confirmed zero overlapping files between the two commits, then ran `git pull --rebase && git push`, updating `origin/main` cleanly to `bf6b496 Demo Plan WIP`.
- Verified `ai-sdlc-demo-start.code-workspace` (`{"folders": [{"path": "."}], "settings": {}}`) and documented the fix: reopen the renamed workspace file via **File → Open Workspace from File…** (or open the `ai-sdlc-demo` folder directly).

---

## Reusable Cookbook Checklist for Future Demo Apps

1. **Keep `main` minimal and clean:** Architecture/conventions only in `.github/copilot-instructions.md`; add SDLC rules on `step-1-plan` for a clean live diff.
2. **Design features with both visual payoff and crisp invariants:** Server-computed flags/sorting + clear boundary tests make spec-first value obvious to an audience.
3. **Stack checkpoint branches:** `main` (baseline) → `step-1-plan` (spec only) → `step-2-execute` (working implementation + passing tests) so you can always fast-forward or recover.
4. **Use Task 1 to prove scope + test gates live, then fast-forward:** Let the audience see real approval gates and a scoped test failure/recovery without burning 8+ minutes waiting on repetitive tasks.
5. **Reload/cache-bust the browser after branch switches:** Avoid stale cached JS/HTML talking to a reloaded backend.
6. **Verify `git status` and `git pull --rebase` before pushing:** Avoid workspace-file renames or untracked `.DS_Store` files surprising you before a talk.
