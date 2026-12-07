const path = require("path");
const express = require("express");
const questions = require("./questions");

const app = express();
const PORT = process.env.PORT || 3000;

app.use(express.json());
app.use(express.static(path.join(__dirname, "public")));

app.get("/api/questions", (req, res) => {
  res.json(
    questions.map(({ id, question, options, difficulty }) => ({
      id,
      question,
      options,
      difficulty,
    }))
  );
});

app.post("/api/answers", (req, res) => {
  const { questionId, answer } = req.body || {};
  const question = questions.find((item) => item.id === Number(questionId));

  if (!question) {
    return res.status(404).json({ error: "Question not found." });
  }

  if (typeof answer !== "string" || !answer.trim()) {
    return res.status(400).json({ error: "Answer is required." });
  }

  const correct =
    answer.trim().toLowerCase() === question.answer.trim().toLowerCase();

  res.json({ correct, correctAnswer: question.answer });
});

app.use((req, res) => {
  res.status(404).json({ error: "Route not found." });
});

app.use((error, req, res, next) => {
  console.error(error);
  res.status(500).json({ error: "Internal server error." });
});

app.listen(PORT, () => {
  console.log(`Quiz game running at http://localhost:${PORT}`);
});

module.exports = app;
