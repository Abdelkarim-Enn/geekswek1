const form = document.querySelector("#guess-form");
const playerInput = document.querySelector("#player");
const difficultySelect = document.querySelector("#difficulty");
const emojiElement = document.querySelector("#emoji");
const timerElement = document.querySelector("#timer");
const optionsElement = document.querySelector("#options");
const submitButton = document.querySelector("#submit");
const hintButton = document.querySelector("#hint");
const hintText = document.querySelector("#hint-text");
const nextButton = document.querySelector("#next");
const resetButton = document.querySelector("#reset");
const feedbackElement = document.querySelector("#feedback");
const scoreElement = document.querySelector("#score");
const leaderboardBody = document.querySelector("#leaderboard");

let currentQuestion = null;
let timerId = null;

async function request(url, options) {
  const response = await fetch(url, options);
  const data = await response.json();

  if (!response.ok) {
    throw new Error(data.error || "Request failed.");
  }

  return data;
}

function renderLeaderboard(entries) {
  leaderboardBody.innerHTML = "";

  entries.forEach((entry, index) => {
    const row = document.createElement("tr");
    [index + 1, entry.name, entry.score, entry.attempts].forEach((value) => {
      const cell = document.createElement("td");
      cell.textContent = value;
      row.appendChild(cell);
    });
    leaderboardBody.appendChild(row);
  });
}

function renderQuestion() {
  emojiElement.textContent = currentQuestion.emoji;
  optionsElement.innerHTML = "";

  currentQuestion.options.forEach((name) => {
    const label = document.createElement("label");
    const input = document.createElement("input");

    input.type = "radio";
    input.name = "guess";
    input.value = name;
    label.appendChild(input);
    label.appendChild(document.createTextNode(` ${name}`));
    optionsElement.appendChild(label);
  });

  feedbackElement.textContent = "";
  feedbackElement.className = "";
  hintText.textContent = "";
  submitButton.disabled = false;
  nextButton.hidden = true;
}

function startTimer() {
  if (timerId) {
    clearInterval(timerId);
  }

  if (!currentQuestion.seconds) {
    timerElement.textContent = "No time limit";
    return;
  }

  let remaining = currentQuestion.seconds;
  timerElement.textContent = `${remaining}s left`;

  timerId = setInterval(() => {
    remaining -= 1;
    timerElement.textContent = `${remaining}s left`;

    if (remaining <= 0) {
      clearInterval(timerId);
      submitGuess("");
    }
  }, 1000);
}

async function loadQuestion() {
  if (timerId) {
    clearInterval(timerId);
  }

  const difficulty = difficultySelect.value;
  currentQuestion = await request(`/api/question?difficulty=${difficulty}`);

  renderQuestion();
  startTimer();
}

async function submitGuess(guess) {
  if (!currentQuestion || submitButton.disabled) {
    return;
  }

  if (timerId) {
    clearInterval(timerId);
  }

  const result = await request("/api/guess", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      questionId: currentQuestion.id,
      guess,
      player: playerInput.value,
    }),
  });

  feedbackElement.textContent = result.feedback;
  feedbackElement.className = result.correct ? "correct" : "incorrect";
  scoreElement.textContent = result.score;
  renderLeaderboard(result.leaderboard);

  submitButton.disabled = true;
  nextButton.hidden = false;
}

form.addEventListener("submit", (event) => {
  event.preventDefault();
  submitGuess(form.elements.guess.value || "");
});

difficultySelect.addEventListener("change", loadQuestion);

hintButton.addEventListener("click", async () => {
  if (!currentQuestion) {
    return;
  }

  const result = await request(`/api/questions/${currentQuestion.id}/hint`);
  hintText.textContent = `Hint: ${result.hint}`;
});

nextButton.addEventListener("click", loadQuestion);

resetButton.addEventListener("click", async () => {
  const result = await request("/api/reset", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ player: playerInput.value }),
  });

  scoreElement.textContent = result.score;
  renderLeaderboard(result.leaderboard);
  loadQuestion();
});

loadQuestion();
