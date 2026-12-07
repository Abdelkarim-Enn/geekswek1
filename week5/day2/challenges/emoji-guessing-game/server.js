const path = require("path");
const express = require("express");
const game = require("./game");

const app = express();
const PORT = process.env.PORT || 3000;

app.use(express.json());
app.use(express.static(path.join(__dirname, "public")));

app.get("/api/difficulties", (req, res) => {
  res.json(Object.keys(game.difficulties));
});

app.get("/api/question", (req, res) => {
  res.json(game.newQuestion(req.query.difficulty));
});

app.get("/api/questions/:id/hint", (req, res) => {
  const hint = game.getHint(req.params.id);

  if (!hint) {
    return res.status(404).json({ error: "Question not found." });
  }

  res.json({ hint });
});

app.post("/api/guess", (req, res) => {
  const { questionId, guess, player } = req.body || {};
  const result = game.submitGuess({ questionId, guess, player });

  if (result.error) {
    return res.status(400).json(result);
  }

  res.json(result);
});

app.post("/api/reset", (req, res) => {
  const leaderboard = game.resetScore(req.body && req.body.player);
  res.json({ score: 0, leaderboard });
});

app.get("/api/leaderboard", (req, res) => {
  res.json(game.leaderboard());
});

app.use((req, res) => {
  res.status(404).json({ error: "Route not found." });
});

app.use((error, req, res, next) => {
  console.error(error);
  res.status(500).json({ error: "Internal server error." });
});

app.listen(PORT, () => {
  console.log(`Emoji guessing game running at http://localhost:${PORT}`);
});

module.exports = app;
