const express = require("express");

const ordersRouter = require("./routes/orders");

const app = express();
const PORT = process.env.PORT || 3004;

app.use(express.json());

app.use("/orders", ordersRouter);

app.get("/health", (req, res) => {
  res.json({ status: "ok" });
});

app.use((req, res) => {
  res.status(404).json({ error: "Route not found." });
});

app.use((error, req, res, next) => {
  console.error(error);
  res.status(500).json({ error: "Internal server error." });
});

app.listen(PORT, () => {
  console.log(`Orders API running at http://localhost:${PORT}`);
});

module.exports = app;
