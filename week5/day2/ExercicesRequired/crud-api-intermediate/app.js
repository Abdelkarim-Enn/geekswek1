const axios = require("axios");
const express = require("express");

const app = express();
const PORT = process.env.PORT || 5000;

const externalApi = axios.create({
  baseURL: "https://jsonplaceholder.typicode.com",
  timeout: 10000,
});

app.use(express.json());

function parseId(value) {
  const id = Number(value);
  return Number.isInteger(id) && id > 0 ? id : null;
}

function validatePostPayload(payload, partial = false) {
  const errors = [];

  if (!partial || payload.title !== undefined) {
    if (typeof payload.title !== "string" || !payload.title.trim()) {
      errors.push("title must be a non-empty string");
    }
  }

  if (!partial || payload.body !== undefined) {
    if (typeof payload.body !== "string" || !payload.body.trim()) {
      errors.push("body must be a non-empty string");
    }
  }

  if (!partial || payload.userId !== undefined) {
    if (!Number.isInteger(payload.userId) || payload.userId <= 0) {
      errors.push("userId must be a positive integer");
    }
  }

  return errors;
}

function sendExternalError(error, res) {
  const status = error.response && error.response.status === 404 ? 404 : 502;
  const details = error.response ? error.response.data : error.message;

  console.error("External API request failed:", details);
  res.status(status).json({ error: "External API request failed.", details });
}

app.get("/api/posts", async (req, res) => {
  try {
    const response = await externalApi.get("/posts");

    console.log(`Retrieved ${response.data.length} posts and sent the response.`);
    res.json(response.data);
  } catch (error) {
    sendExternalError(error, res);
  }
});

app.get("/api/posts/:id", async (req, res) => {
  const id = parseId(req.params.id);

  if (!id) {
    return res.status(400).json({ error: "id must be a positive integer." });
  }

  try {
    const response = await externalApi.get(`/posts/${id}`);

    console.log(`Retrieved post ${id} and sent the response.`);
    res.json(response.data);
  } catch (error) {
    sendExternalError(error, res);
  }
});

app.post("/api/posts", async (req, res) => {
  const { title, body, userId } = req.body || {};
  const errors = validatePostPayload({ title, body, userId });

  if (errors.length) {
    return res.status(400).json({ error: "Invalid post.", details: errors });
  }

  try {
    const response = await externalApi.post("/posts", {
      title: title.trim(),
      body: body.trim(),
      userId,
    });

    console.log(`Created post ${response.data.id} and sent the response.`);
    res.status(201).json(response.data);
  } catch (error) {
    sendExternalError(error, res);
  }
});

app.put("/api/posts/:id", async (req, res) => {
  const id = parseId(req.params.id);

  if (!id) {
    return res.status(400).json({ error: "id must be a positive integer." });
  }

  const { title, body, userId } = req.body || {};
  const errors = validatePostPayload({ title, body, userId }, true);

  if (errors.length || (!title && !body && !userId)) {
    return res.status(400).json({
      error: "Provide at least one valid field to update.",
      details: errors,
    });
  }

  try {
    const response = await externalApi.put(`/posts/${id}`, {
      title: title === undefined ? undefined : String(title).trim(),
      body: body === undefined ? undefined : String(body).trim(),
      userId,
    });

    console.log(`Updated post ${id} and sent the response.`);
    res.json(response.data);
  } catch (error) {
    sendExternalError(error, res);
  }
});

app.delete("/api/posts/:id", async (req, res) => {
  const id = parseId(req.params.id);

  if (!id) {
    return res.status(400).json({ error: "id must be a positive integer." });
  }

  try {
    await externalApi.delete(`/posts/${id}`);

    console.log(`Deleted post ${id} and sent the response.`);
    res.json({ message: "Post deleted.", id });
  } catch (error) {
    sendExternalError(error, res);
  }
});

app.use((req, res) => {
  res.status(404).json({ error: "Route not found." });
});

app.use((error, req, res, next) => {
  console.error(error);
  res.status(500).json({ error: "Internal server error." });
});

app.listen(PORT, () => {
  console.log(`Intermediate CRUD API running at http://localhost:${PORT}`);
});

module.exports = app;
