const { randomUUID } = require("crypto");
const emojis = require("./emojis");

const difficulties = {
  easy: { options: 4, seconds: 0 },
  medium: { options: 6, seconds: 20 },
  hard: { options: 8, seconds: 10 },
};

const questions = new Map();
const players = new Map();

function shuffle(items) {
  const result = [...items];

  for (let i = result.length - 1; i > 0; i -= 1) {
    const j = Math.floor(Math.random() * (i + 1));
    [result[i], result[j]] = [result[j], result[i]];
  }

  return result;
}

function getPlayer(name) {
  const displayName = (name || "Anonymous").trim() || "Anonymous";
  const key = displayName.toLowerCase();

  if (!players.has(key)) {
    players.set(key, { name: displayName, score: 0, attempts: 0, correct: 0 });
  }

  return players.get(key);
}

function newQuestion(difficulty = "easy") {
  const settings = difficulties[difficulty] || difficulties.easy;
  const answer = emojis[Math.floor(Math.random() * emojis.length)];
  const distractors = shuffle(
    emojis.filter((item) => item.name !== answer.name)
  )
    .slice(0, settings.options - 1)
    .map((item) => item.name);

  const id = randomUUID();
  const expiresAt = settings.seconds
    ? Date.now() + settings.seconds * 1000
    : null;

  questions.set(id, {
    answer: answer.name,
    emoji: answer.emoji,
    hint: answer.hint,
    options: shuffle([answer.name, ...distractors]),
    expiresAt,
  });

  return {
    id,
    emoji: answer.emoji,
    options: questions.get(id).options,
    difficulty,
    seconds: settings.seconds,
    expiresAt,
  };
}

function getHint(id) {
  const question = questions.get(id);
  return question ? question.hint : null;
}

function submitGuess({ questionId, guess, player }) {
  const question = questions.get(questionId);

  if (!question) {
    return { error: "That question is no longer active. Get a new emoji." };
  }

  questions.delete(questionId);

  const currentPlayer = getPlayer(player);
  const expired = question.expiresAt !== null && Date.now() > question.expiresAt;
  const correct =
    !expired &&
    typeof guess === "string" &&
    guess.trim().toLowerCase() === question.answer.toLowerCase();

  currentPlayer.attempts += 1;

  if (correct) {
    currentPlayer.score += 1;
    currentPlayer.correct += 1;
  }

  const feedback = expired
    ? `Time's up! It was ${question.answer}.`
    : correct
      ? `Correct! It's ${question.answer}.`
      : `Not quite! It was ${question.answer}.`;

  return {
    correct,
    expired,
    correctName: question.answer,
    score: currentPlayer.score,
    feedback,
    leaderboard: leaderboard(),
  };
}

function leaderboard(limit = 5) {
  return [...players.values()]
    .sort((a, b) => b.score - a.score || a.name.localeCompare(b.name))
    .slice(0, limit)
    .map(({ name, score, attempts }) => ({ name, score, attempts }));
}

function resetScore(name) {
  const currentPlayer = getPlayer(name);
  currentPlayer.score = 0;
  currentPlayer.attempts = 0;
  currentPlayer.correct = 0;

  return leaderboard();
}

module.exports = {
  difficulties,
  newQuestion,
  getHint,
  submitGuess,
  leaderboard,
  resetScore,
};
