const express = require("express");

const ordersRouter = require("./routes/orders");
const policiesRouter = require("./routes/policies");

const app = express();
const PORT = process.env.PORT || 3005;

app.use(express.json());

app.get("/health", (req, res) => {
  res.json({ status: "ok" });
});

app.use("/orders", ordersRouter);
app.use("/policies", policiesRouter);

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
