const express = require("express");
const indexRouter = require("./routes/index");

const app = express();
const PORT = process.env.PORT || 3000;

app.use(express.json());

app.use("/", indexRouter);

app.use((req, res) => {
  res.status(404).send("<h1>404 - Route not found</h1>");
});

app.listen(PORT, () => {
  console.log(`Basic routes app running at http://localhost:${PORT}`);
});

module.exports = app;
