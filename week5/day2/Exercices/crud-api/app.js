const express = require("express");
const { fetchPosts } = require("./data/dataService");

const app = express();
const PORT = process.env.PORT || 5000;

app.use(express.json());

app.get("/posts", async (req, res) => {
  try {
    const posts = await fetchPosts();

    console.log(`Retrieved ${posts.length} posts from JSONPlaceholder.`);
    res.json(posts);
  } catch (error) {
    console.error(error.message);
    res.status(502).json({ error: "Could not fetch posts from the external API." });
  }
});

app.get("/api/posts", async (req, res) => {
  try {
    const posts = await fetchPosts();

    console.log(`Retrieved ${posts.length} posts from JSONPlaceholder.`);
    res.json(posts);
  } catch (error) {
    console.error(error.message);
    res.status(502).json({ error: "Could not fetch posts from the external API." });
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
  console.log(`CRUD API running at http://localhost:${PORT}`);
});

module.exports = app;
