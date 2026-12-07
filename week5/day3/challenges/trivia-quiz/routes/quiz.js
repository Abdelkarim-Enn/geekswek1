const { randomUUID } = require("crypto");
const express = require("express");
const questions = require("../questions");

const router = express.Router();

const sessions = new Map();
const COOKIE_NAME = "quizSession";
const TOTAL = questions.length;

function parseCookies(header) {
  const cookies = {};

  (header || "").split(";").forEach((pair) => {
    const index = pair.indexOf("=");

    if (index === -1) {
      return;
    }

    const key = pair.slice(0, index).trim();
    const value = pair.slice(index + 1).trim();
    cookies[key] = decodeURIComponent(value);
  });

  return cookies;
}

function getSession(req, res) {
  const cookies = parseCookies(req.headers.cookie);
  let id = cookies[COOKIE_NAME];
  let session = id ? sessions.get(id) : null;

  if (!session) {
    id = randomUUID();
    session = { index: 0, score: 0, finished: false };
    sessions.set(id, session);
    res.cookie(COOKIE_NAME, id, { httpOnly: true, sameSite: "lax" });
  }

  return session;
}

function escapeHtml(value) {
  return String(value)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

function layout(content) {
  return `<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>Trivia Quiz</title>
    <link rel="stylesheet" href="/style.css" />
  </head>
  <body>
    <main class="quiz-card">
      ${content}
    </main>
  </body>
</html>`;
}

function renderFeedback(feedback) {
  if (!feedback) {
    return "";
  }

  return `<p class="feedback ${feedback.correct ? "correct" : "incorrect"}">${escapeHtml(
    feedback.message
  )}</p>`;
}

function renderQuestion(session, feedback = null) {
  const current = questions[session.index];
  const number = session.index + 1;
  const percent = Math.round((session.index / TOTAL) * 100);

  return layout(`
    <header class="status">
      <span>Question ${number} of ${TOTAL}</span>
      <span>Score: <strong>${session.score}</strong></span>
    </header>

    <div class="progress" aria-hidden="true">
      <div class="progress-bar" style="width: ${percent}%"></div>
    </div>

    ${renderFeedback(feedback)}

    <h1>${escapeHtml(current.question)}</h1>

    <form action="/quiz" method="POST" autocomplete="off">
      <label for="answer">Your answer</label>
      <input id="answer" name="answer" type="text" placeholder="Type your answer..." required autofocus />
      <button type="submit">Submit answer</button>
    </form>
  `);
}

function renderScore(session) {
  const message =
    session.score === TOTAL
      ? "Perfect score! You are a trivia champion."
      : session.score >= TOTAL / 2
        ? "Nice work, you know your stuff!"
        : "Keep practicing, you will get them all next time.";

  return layout(`
    <h1>Quiz complete!</h1>
    <p class="final-score">You scored <strong>${session.score}</strong> out of <strong>${TOTAL}</strong>.</p>
    <p>${message}</p>
    <a class="play-again" href="/quiz?restart=1">Play again</a>
  `);
}

// GET /quiz - start the quiz and display the current question
router.get("/", (req, res) => {
  const session = getSession(req, res);

  if (req.query.restart === "1") {
    session.index = 0;
    session.score = 0;
    session.finished = false;

    return res.send(renderQuestion(session));
  }

  if (session.finished) {
    return res.redirect("/quiz/score");
  }

  res.send(renderQuestion(session));
});

// POST /quiz - submit an answer and move to the next question
router.post("/", (req, res) => {
  const session = getSession(req, res);

  if (session.finished) {
    return res.redirect("/quiz/score");
  }

  const current = questions[session.index];
  const answer = typeof req.body.answer === "string" ? req.body.answer.trim() : "";
  const correct = answer.toLowerCase() === current.answer.toLowerCase();

  if (correct) {
    session.score += 1;
  }

  const feedback = {
    correct,
    message: correct
      ? `Correct! The answer is ${current.answer}.`
      : `Not quite. The correct answer is ${current.answer}.`,
  };

  session.index += 1;

  if (session.index >= TOTAL) {
    session.finished = true;

    return res.redirect("/quiz/score");
  }

  res.send(renderQuestion(session, feedback));
});

// GET /quiz/score - display the final score
router.get("/score", (req, res) => {
  const session = getSession(req, res);

  if (!session.finished) {
    return res.redirect("/quiz");
  }

  res.send(renderScore(session));
});

module.exports = router;
