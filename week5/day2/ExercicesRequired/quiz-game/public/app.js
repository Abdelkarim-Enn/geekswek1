const form = document.querySelector("#quiz-form");
const questionElement = document.querySelector("#question");
const difficultyElement = document.querySelector("#difficulty");
const optionsElement = document.querySelector("#options");
const submitButton = document.querySelector("#submit");
const nextButton = document.querySelector("#next");
const restartButton = document.querySelector("#restart");
const feedbackElement = document.querySelector("#feedback");
const scoreElement = document.querySelector("#score");
const progressElement = document.querySelector("#progress");
const resultsElement = document.querySelector("#results");
const finalScoreElement = document.querySelector("#final-score");

let questions = [];
let currentIndex = 0;
let score = 0;
let answered = false;

async function request(url, options) {
  const response = await fetch(url, options);
  const data = await response.json();

  if (!response.ok) {
    throw new Error(data.error || "Request failed.");
  }

  return data;
}

function renderQuestion() {
  const current = questions[currentIndex];

  questionElement.textContent = current.question;
  difficultyElement.textContent = `Difficulty: ${current.difficulty}`;
  progressElement.textContent = `Question ${currentIndex + 1} of ${questions.length}`;
  optionsElement.innerHTML = "";
  feedbackElement.textContent = "";
  feedbackElement.className = "";
  answered = false;
  submitButton.disabled = false;
  nextButton.hidden = true;
  resultsElement.hidden = true;

  current.options.forEach((option) => {
    const label = document.createElement("label");
    const input = document.createElement("input");

    input.type = "radio";
    input.name = "answer";
    input.value = option;
    input.required = true;

    label.appendChild(input);
    label.appendChild(document.createTextNode(` ${option}`));
    optionsElement.appendChild(label);
  });
}

function showResults() {
  form.hidden = true;
  nextButton.hidden = true;
  resultsElement.hidden = false;
  finalScoreElement.textContent = `You scored ${score} out of ${questions.length}.`;
}

async function submitAnswer(event) {
  event.preventDefault();

  if (answered) {
    return;
  }

  answered = true;
  submitButton.disabled = true;

  const answer = form.elements.answer.value;
  const current = questions[currentIndex];

  try {
    const result = await request("/api/answers", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ questionId: current.id, answer }),
    });

    if (result.correct) {
      score += 1;
      scoreElement.textContent = score;
      feedbackElement.textContent = "Correct!";
      feedbackElement.className = "correct";
    } else {
      feedbackElement.textContent = `Not quite. The answer was ${result.correctAnswer}.`;
      feedbackElement.className = "incorrect";
    }

    nextButton.textContent =
      currentIndex === questions.length - 1 ? "See results" : "Next question";
    nextButton.hidden = false;
  } catch (error) {
    feedbackElement.textContent = error.message;
    feedbackElement.className = "incorrect";
    answered = false;
    submitButton.disabled = false;
  }
}

function nextQuestion() {
  if (currentIndex === questions.length - 1) {
    showResults();
    return;
  }

  currentIndex += 1;
  renderQuestion();
}

async function loadQuestions() {
  try {
    questions = await request("/api/questions");
    score = 0;
    currentIndex = 0;
    scoreElement.textContent = score;
    form.hidden = false;
    renderQuestion();
  } catch (error) {
    questionElement.textContent = error.message;
  }
}

form.addEventListener("submit", submitAnswer);
nextButton.addEventListener("click", nextQuestion);
restartButton.addEventListener("click", loadQuestions);

loadQuestions();
