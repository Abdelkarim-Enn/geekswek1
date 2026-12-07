const express = require("express");

const app = express();
const PORT = process.env.PORT || 5000;

let nextId = 1;
const todos = [];

app.use(express.json());

function parseId(value) {
  const id = Number(value);
  return Number.isInteger(id) && id > 0 ? id : null;
}

function validateTodo(payload, partial = false) {
  const errors = [];

  if (!partial || payload.title !== undefined) {
    if (typeof payload.title !== "string" || !payload.title.trim()) {
      errors.push("title must be a non-empty string");
    }
  }

  if (!partial || payload.completed !== undefined) {
    if (typeof payload.completed !== "boolean") {
      errors.push("completed must be a boolean");
    }
  }

  return errors;
}

app.post("/api/todos", (req, res) => {
  const { title, completed } = req.body || {};
  const errors = validateTodo({ title, completed: completed === undefined ? false : completed });

  if (errors.length) {
    return res.status(400).json({ error: "Invalid todo.", details: errors });
  }

  const todo = {
    id: nextId,
    title: title.trim(),
    completed: completed === undefined ? false : completed,
  };

  nextId += 1;
  todos.push(todo);

  res.status(201).json(todo);
});

app.get("/api/todos", (req, res) => {
  const { completed } = req.query;

  if (completed === undefined) {
    return res.json(todos);
  }

  if (completed !== "true" && completed !== "false") {
    return res.status(400).json({ error: "completed filter must be true or false." });
  }

  const expected = completed === "true";
  res.json(todos.filter((todo) => todo.completed === expected));
});

app.get("/api/todos/:id", (req, res) => {
  const id = parseId(req.params.id);

  if (!id) {
    return res.status(400).json({ error: "id must be a positive integer." });
  }

  const todo = todos.find((item) => item.id === id);

  if (!todo) {
    return res.status(404).json({ error: "Todo not found." });
  }

  res.json(todo);
});

app.put("/api/todos/:id", (req, res) => {
  const id = parseId(req.params.id);

  if (!id) {
    return res.status(400).json({ error: "id must be a positive integer." });
  }

  const todo = todos.find((item) => item.id === id);

  if (!todo) {
    return res.status(404).json({ error: "Todo not found." });
  }

  const { title, completed } = req.body || {};

  if (title === undefined && completed === undefined) {
    return res.status(400).json({ error: "Provide title or completed to update." });
  }

  const errors = validateTodo({ title, completed }, true);

  if (errors.length) {
    return res.status(400).json({ error: "Invalid todo.", details: errors });
  }

  if (title !== undefined) {
    todo.title = title.trim();
  }

  if (completed !== undefined) {
    todo.completed = completed;
  }

  res.json(todo);
});

app.delete("/api/todos/:id", (req, res) => {
  const id = parseId(req.params.id);

  if (!id) {
    return res.status(400).json({ error: "id must be a positive integer." });
  }

  const index = todos.findIndex((item) => item.id === id);

  if (index === -1) {
    return res.status(404).json({ error: "Todo not found." });
  }

  const [deleted] = todos.splice(index, 1);
  res.json({ message: "Todo deleted.", todo: deleted });
});

app.use((req, res) => {
  res.status(404).json({ error: "Route not found." });
});

app.use((error, req, res, next) => {
  console.error(error);
  res.status(500).json({ error: "Internal server error." });
});

app.listen(PORT, () => {
  console.log(`Todo API running at http://localhost:${PORT}`);
});

module.exports = app;
