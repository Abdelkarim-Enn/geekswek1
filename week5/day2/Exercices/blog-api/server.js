const express = require("express");

const app = express();
const PORT = process.env.PORT || 3000;

let nextId = 4;
const posts = [
  { id: 1, title: "First post", content: "Welcome to the blog." },
  { id: 2, title: "Learning Express", content: "Routes make APIs simple." },
  { id: 3, title: "Node.js modules", content: "Reusable code stays organized." },
];

app.use(express.json());

app.get("/posts", (req, res) => {
  res.json(posts);
});

app.get("/posts/:id", (req, res) => {
  const id = Number(req.params.id);
  const post = posts.find((item) => item.id === id);

  if (!post) {
    return res.status(404).json({ error: "Post not found." });
  }

  res.json(post);
});

app.post("/posts", (req, res) => {
  const { title, content } = req.body || {};

  if (typeof title !== "string" || !title.trim() || typeof content !== "string" || !content.trim()) {
    return res.status(400).json({ error: "Title and content are required." });
  }

  const post = { id: nextId, title: title.trim(), content: content.trim() };
  nextId += 1;
  posts.push(post);

  res.status(201).json(post);
});

app.put("/posts/:id", (req, res) => {
  const id = Number(req.params.id);
  const post = posts.find((item) => item.id === id);

  if (!post) {
    return res.status(404).json({ error: "Post not found." });
  }

  const { title, content } = req.body || {};

  if (typeof title !== "string" || !title.trim() || typeof content !== "string" || !content.trim()) {
    return res.status(400).json({ error: "Title and content are required." });
  }

  post.title = title.trim();
  post.content = content.trim();

  res.json(post);
});

app.delete("/posts/:id", (req, res) => {
  const id = Number(req.params.id);
  const index = posts.findIndex((item) => item.id === id);

  if (index === -1) {
    return res.status(404).json({ error: "Post not found." });
  }

  const [deleted] = posts.splice(index, 1);
  res.json({ message: "Post deleted.", post: deleted });
});

app.use((req, res) => {
  res.status(404).json({ error: "Route not found." });
});

app.use((error, req, res, next) => {
  console.error(error);
  res.status(500).json({ error: "Internal server error." });
});

app.listen(PORT, () => {
  console.log(`Blog API running at http://localhost:${PORT}`);
});

module.exports = app;
