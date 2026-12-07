const express = require("express");
const store = require("../data/store");

const router = express.Router();

function parseId(value) {
  const id = Number(value);
  return Number.isInteger(id) && id > 0 ? id : null;
}

function validatePost(payload, partial = false) {
  const errors = [];

  if (!partial || payload.title !== undefined) {
    if (typeof payload.title !== "string" || !payload.title.trim()) {
      errors.push("title must be a non-empty string");
    }
  }

  if (!partial || payload.content !== undefined) {
    if (typeof payload.content !== "string" || !payload.content.trim()) {
      errors.push("content must be a non-empty string");
    }
  }

  return errors;
}

// GET /posts - list every blog post
router.get("/", (req, res) => {
  res.json(store.list());
});

// GET /posts/:id - retrieve a single blog post
router.get("/:id", (req, res) => {
  const id = parseId(req.params.id);

  if (!id) {
    return res.status(400).json({ error: "id must be a positive integer." });
  }

  const post = store.findById(id);

  if (!post) {
    return res.status(404).json({ error: "Post not found." });
  }

  res.json(post);
});

// POST /posts - create a new blog post
router.post("/", (req, res) => {
  const { title, content } = req.body || {};
  const errors = validatePost({ title, content });

  if (errors.length) {
    return res.status(400).json({ error: "Invalid post.", details: errors });
  }

  const post = store.create({ title: title.trim(), content: content.trim() });

  res.status(201).json(post);
});

// PUT /posts/:id - update a blog post
router.put("/:id", (req, res) => {
  const id = parseId(req.params.id);

  if (!id) {
    return res.status(400).json({ error: "id must be a positive integer." });
  }

  const post = store.findById(id);

  if (!post) {
    return res.status(404).json({ error: "Post not found." });
  }

  const { title, content } = req.body || {};

  if (title === undefined && content === undefined) {
    return res.status(400).json({ error: "Provide title or content to update." });
  }

  const errors = validatePost({ title, content }, true);

  if (errors.length) {
    return res.status(400).json({ error: "Invalid post.", details: errors });
  }

  const updated = store.update(post, {
    title: title === undefined ? undefined : title.trim(),
    content: content === undefined ? undefined : content.trim(),
  });

  res.json(updated);
});

// DELETE /posts/:id - remove a blog post
router.delete("/:id", (req, res) => {
  const id = parseId(req.params.id);

  if (!id) {
    return res.status(400).json({ error: "id must be a positive integer." });
  }

  const post = store.findById(id);

  if (!post) {
    return res.status(404).json({ error: "Post not found." });
  }

  const deleted = store.remove(post);

  res.json({ message: "Post deleted.", post: deleted });
});

module.exports = router;
