const express = require("express");

const app = express();
const PORT = process.env.PORT || 5000;

let nextId = 4;
const books = [
  { id: 1, title: "1984", author: "George Orwell", publishedYear: 1949 },
  { id: 2, title: "The Hobbit", author: "J.R.R. Tolkien", publishedYear: 1937 },
  { id: 3, title: "Clean Code", author: "Robert C. Martin", publishedYear: 2008 },
];

app.use(express.json());

app.get("/api/books", (req, res) => {
  res.json(books);
});

app.get("/api/books/:bookId", (req, res) => {
  const bookId = Number(req.params.bookId);
  const book = books.find((item) => item.id === bookId);

  if (!book) {
    return res.status(404).json({ error: "Book not found" });
  }

  res.status(200).json(book);
});

app.post("/api/books", (req, res) => {
  const { title, author, publishedYear } = req.body || {};

  if (
    typeof title !== "string" ||
    !title.trim() ||
    typeof author !== "string" ||
    !author.trim() ||
    !Number.isInteger(publishedYear)
  ) {
    return res.status(400).json({ error: "Title, author and publishedYear are required." });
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

app.put("/api/books/:bookId", (req, res) => {
  const bookId = Number(req.params.bookId);
  const book = books.find((item) => item.id === bookId);

  if (!book) {
    return res.status(404).json({ error: "Book not found" });
  }

  const { title, author, publishedYear } = req.body || {};

  if (typeof title === "string" && title.trim()) {
    book.title = title.trim();
  }

  if (typeof author === "string" && author.trim()) {
    book.author = author.trim();
  }

  if (Number.isInteger(publishedYear)) {
    book.publishedYear = publishedYear;
  }

  res.json(book);
});

app.delete("/api/books/:bookId", (req, res) => {
  const bookId = Number(req.params.bookId);
  const index = books.findIndex((item) => item.id === bookId);

  if (index === -1) {
    return res.status(404).json({ error: "Book not found" });
  }

  const [deleted] = books.splice(index, 1);
  res.json({ message: "Book deleted", book: deleted });
});

app.use((req, res) => {
  res.status(404).json({ error: "Route not found" });
});

app.use((error, req, res, next) => {
  console.error(error);
  res.status(500).json({ error: "Internal server error" });
});

app.listen(PORT, () => {
  console.log(`Book API running at http://localhost:${PORT}`);
});

module.exports = app;
