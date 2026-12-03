const form = document.getElementById("todo-form");
const titleInput = document.getElementById("todo-title");
const dueDateInput = document.getElementById("todo-due-date");
const viewAllButton = document.getElementById("view-all");
const viewOverdueButton = document.getElementById("view-overdue");
const list = document.getElementById("todo-list");
const empty = document.getElementById("empty");
const result = document.getElementById("result");
const themeToggle = document.getElementById("theme-toggle");

let currentView = "all";

function updateThemeButton() {
  const isDark = document.documentElement.getAttribute("data-theme") === "dark";
  themeToggle.textContent = isDark ? "Light mode" : "Dark mode";
  themeToggle.setAttribute("aria-pressed", String(isDark));
}

themeToggle.addEventListener("click", () => {
  const next = document.documentElement.getAttribute("data-theme") === "dark" ? "light" : "dark";
  document.documentElement.setAttribute("data-theme", next);
  try { localStorage.setItem("theme", next); } catch {}
  updateThemeButton();
});

updateThemeButton();

async function request(path, options = {}) {
  const response = await fetch(path, options);
  if (!response.ok) {
    throw new Error(`Request failed: ${response.status}`);
  }
  return response.status === 204 ? null : response.json();
}

function updateViewButtons() {
  const isOverdue = currentView === "overdue";
  viewAllButton.classList.toggle("active", !isOverdue);
  viewAllButton.setAttribute("aria-pressed", String(!isOverdue));
  viewOverdueButton.classList.toggle("active", isOverdue);
  viewOverdueButton.setAttribute("aria-pressed", String(isOverdue));
}

async function setView(view) {
  currentView = view;
  updateViewButtons();
  result.textContent = "";
  try {
    await loadTodos();
  } catch (error) {
    empty.textContent = "";
    result.textContent = `Error: ${error.message}`;
  }
}

viewAllButton.addEventListener("click", () => setView("all"));
viewOverdueButton.addEventListener("click", () => setView("overdue"));

async function loadTodos() {
  const path = currentView === "overdue" ? "/api/todos?overdue=true" : "/api/todos";
  const todos = await request(path);
  list.replaceChildren();
  empty.textContent =
    todos.length === 0
      ? currentView === "overdue"
        ? "No overdue to-dos."
        : "No to-dos yet."
      : "";
  for (const todo of todos) {
    const item = document.createElement("li");
    item.classList.toggle("complete", todo.is_complete);
    const title = document.createElement("span");
    title.className = "todo-title";
    title.textContent = todo.title;
    item.append(title);

    if (todo.due_date) {
      const dueDate = document.createElement("span");
      dueDate.className = "todo-due-date";
      dueDate.textContent = `Due ${todo.due_date}`;
      item.append(dueDate);
    }

    if (todo.is_overdue) {
      const badge = document.createElement("span");
      badge.className = "overdue-badge";
      badge.textContent = "Overdue";
      item.append(badge);
    }

    const complete = document.createElement("button");
    complete.type = "button";
    complete.textContent = todo.is_complete ? "Completed" : "Complete";
    complete.disabled = todo.is_complete;
    complete.setAttribute("aria-label", `Complete ${todo.title}`);
    complete.addEventListener("click", () => changeTodo(
      complete, `/api/todos/${todo.id}/complete`, "PATCH"
    ));
    const remove = document.createElement("button");
    remove.type = "button";
    remove.textContent = "Delete";
    remove.setAttribute("aria-label", `Delete ${todo.title}`);
    remove.addEventListener("click", () => changeTodo(
      remove, `/api/todos/${todo.id}`, "DELETE"
    ));
    item.append(complete, remove);
    list.append(item);
  }
}

async function changeTodo(button, path, method) {
  result.textContent = "";
  button.disabled = true;
  try {
    await request(path, { method });
    await loadTodos();
  } catch (error) {
    result.textContent = `Error: ${error.message}`;
  } finally {
    button.disabled = false;
  }
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const title = titleInput.value.trim();
  if (!title) {
    result.textContent = "Enter a to-do title.";
    titleInput.focus();
    return;
  }
  const dueDate = dueDateInput.value || null;
  result.textContent = "";
  const button = form.querySelector("button");
  button.disabled = true;
  try {
    await request("/api/todos", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ title, due_date: dueDate }),
    });
    form.reset();
    await loadTodos();
    titleInput.focus();
  } catch (error) {
    result.textContent = `Error: ${error.message}`;
  } finally {
    button.disabled = false;
  }
});

loadTodos().catch((error) => {
  empty.textContent = "";
  result.textContent = `Error: ${error.message}`;
});
