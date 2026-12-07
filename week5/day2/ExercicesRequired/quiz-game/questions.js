const questions = [
  {
    id: 1,
    question: "Which method parses JSON request bodies in Express?",
    options: ["express.json()", "express.body()", "express.parse()", "express.form()"],
    answer: "express.json()",
    difficulty: "easy",
  },
  {
    id: 2,
    question: "Which Node.js module gives access to the file system?",
    options: ["http", "fs", "path", "url"],
    answer: "fs",
    difficulty: "easy",
  },
  {
    id: 3,
    question: "What does the 'require' function return when loading a CommonJS module?",
    options: [
      "The module's module.exports value",
      "Always a Promise",
      "The filename of the module",
      "The global object",
    ],
    answer: "The module's module.exports value",
    difficulty: "medium",
  },
  {
    id: 4,
    question: "Which HTTP status code means 'Created'?",
    options: ["200", "201", "204", "404"],
    answer: "201",
    difficulty: "easy",
  },
  {
    id: 5,
    question: "In Express, which parameter syntax captures a dynamic URL segment?",
    options: ["/posts/:id", "/posts/{id}", "/posts/?id", "/posts/*id"],
    answer: "/posts/:id",
    difficulty: "medium",
  },
  {
    id: 6,
    question: "Which Axios method sends a POST request?",
    options: ["axios.get()", "axios.post()", "axios.send()", "axios.create()"],
    answer: "axios.post()",
    difficulty: "easy",
  },
  {
    id: 7,
    question: "What is the default port used by the exercises in this project?",
    options: ["3000", "4000", "5000", "8080"],
    answer: "5000",
    difficulty: "medium",
  },
  {
    id: 8,
    question: "Which middleware runs for every request before route handlers when mounted with app.use()?",
    options: [
      "Only error handlers",
      "All matching requests",
      "Only POST requests",
      "Only requests with a JSON body",
    ],
    answer: "All matching requests",
    difficulty: "hard",
  },
];

module.exports = questions;
