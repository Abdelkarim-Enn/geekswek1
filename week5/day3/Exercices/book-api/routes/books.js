const express = require("express");

const router = express.Router();

// Sample in-memory database for storing books
const books = [];
let nextId = 1;

function parseId(value) {
  const id = Number(value);
  return Number.isInteger(id) && id > 0 ? id : null;
}

function validateBook(payload, partial = false) {
  const errors = [];

  if (!partial || payload.title !== undefined) {
    if (typeof payload.title !== "string" || !payload.title.trim()) {
      errors.push("title must be a non-empty string");
    }
  }

  if (!partial || payload.author !== undefined) {
    if (typeof payload.author !== "string" || !payload.author.trim()) {
      errors.push("author must be a non-empty string");
    }
  }

  if (!partial || payload.publishedYear !== undefined) {
    if (!Number.isInteger(payload.publishedYear)) {
      errors.push("publishedYear must be an integer");
    }
  }

  return errors;
}

// Get all books
router.get("/", (req, res) => {
  res.json(books);
});

// Get a single book by ID
router.get("/:id", (req, res) => {
  const id = parseId(req.params.id);

  if (!id) {
    return res.status(400).json({ error: "id must be a positive integer." });
  }

  const book = books.find((item) => item.id === id);

  if (!book) {
    return res.status(404).json({ error: "Book not found." });
  }

  res.json(book);
});

// Add a new book
router.post("/", (req, res) => {
  const { title, author, publishedYear } = req.body || {};
  const errors = validateBook({ title, author, publishedYear });

  if (errors.length) {
    return res.status(400).json({ error: "Invalid book.", details: errors });
  }

  const book = {
    id: nextId,
    title: title.trim(),
    author: author.trim(),
    publishedYear,
  };

  nextId += 1;
  books.push(book);

  res.status(201).json(book);
});

// Update a book by ID
router.put("/:id", (req, res) => {
  const id = parseId(req.params.id);

  if (!id) {
    return res.status(400).json({ error: "id must be a positive integer." });
  }

  const book = books.find((item) => item.id === id);

  if (!book) {
    return res.status(404).json({ error: "Book not found." });
  }

  const { title, author, publishedYear } = req.body || {};

  if (title === undefined && author === undefined && publishedYear === undefined) {
    return res.status(400).json({ error: "Provide at least one field to update." });
  }

  const errors = validateBook({ title, author, publishedYear }, true);

  if (errors.length) {
    return res.status(400).json({ error: "Invalid book.", details: errors });
  }

  if (title !== undefined) {
    book.title = title.trim();
  }

  if (author !== undefined) {
    book.author = author.trim();
  }

  if (publishedYear !== undefined) {
    book.publishedYear = publishedYear;
  }

  res.json(book);
});

// Delete a book by ID
router.delete("/:id", (req, res) => {
  const id = parseId(req.params.id);

  if (!id) {
    return res.status(400).json({ error: "id must be a positive integer." });
  }

  const index = books.findIndex((item) => item.id === id);

  if (index === -1) {
    return res.status(404).json({ error: "Book not found." });
  }

  const [deleted] = books.splice(index, 1);

  res.json({ message: "Book deleted.", book: deleted });
});

module.exports = router;
