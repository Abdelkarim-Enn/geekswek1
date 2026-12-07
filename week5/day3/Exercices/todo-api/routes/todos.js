const express = require("express");

const router = express.Router();

// Sample in-memory database for storing to-do items
const todos = [];
let nextId = 1;

function parseId(value) {
  const id = Number(value);
  return Number.isInteger(id) && id > 0 ? id : null;
}

// Get all to-do items
router.get("/", (req, res) => {
  res.json(todos);
});

// Get a single to-do item by ID
router.get("/:id", (req, res) => {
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

// Add a new to-do item
router.post("/", (req, res) => {
  const { title } = req.body || {};

  if (typeof title !== "string" || !title.trim()) {
    return res.status(400).json({ error: "title is required." });
  }

  const todo = { id: nextId, title: title.trim(), completed: false };
  nextId += 1;
  todos.push(todo);

  res.status(201).json(todo);
});

// Update a to-do item by ID
router.put("/:id", (req, res) => {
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

  if (title !== undefined) {
    if (typeof title !== "string" || !title.trim()) {
      return res.status(400).json({ error: "title must be a non-empty string." });
    }

    todo.title = title.trim();
  }

  if (completed !== undefined) {
    if (typeof completed !== "boolean") {
      return res.status(400).json({ error: "completed must be a boolean." });
    }

    todo.completed = completed;
  }

  res.json(todo);
});

// Delete a to-do item by ID
router.delete("/:id", (req, res) => {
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

module.exports = router;
