const express = require("express");
const todosRouter = require("./routes/todos");

const app = express();
const PORT = process.env.PORT || 3000;

app.use(express.json());

app.use("/todos", todosRouter);

app.use((req, res) => {
  res.status(404).json({ error: "Route not found." });
});

app.use((error, req, res, next) => {
  console.error(error);
  res.status(500).json({ error: "Internal server error." });
});

app.listen(PORT, () => {
  console.log(`Todo API running at http://localhost:${PORT}`);
});

module.exports = app;
