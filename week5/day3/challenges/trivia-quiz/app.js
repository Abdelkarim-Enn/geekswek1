const path = require("path");
const express = require("express");
const quizRouter = require("./routes/quiz");

const app = express();
const PORT = process.env.PORT || 3000;

app.use(express.urlencoded({ extended: true }));
app.use(express.json());
app.use(express.static(path.join(__dirname, "public")));

app.get("/", (req, res) => {
  res.redirect("/quiz");
});

app.use("/quiz", quizRouter);

app.use((req, res) => {
  res.status(404).send("<h1>404 - Route not found</h1>");
});

app.use((error, req, res, next) => {
  console.error(error);
  res.status(500).send("<h1>500 - Internal server error</h1>");
});

app.listen(PORT, () => {
  console.log(`Trivia quiz running at http://localhost:${PORT}/quiz`);
});

module.exports = app;
