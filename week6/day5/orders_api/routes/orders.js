const express = require("express");

const orders = require("../data/orders");

const router = express.Router();
const VALID_STATUSES = ["processing", "shipped", "delivered", "cancelled"];

function findOrder(value) {
  if (typeof value !== "string") return null;
  return orders.get(value.toUpperCase()) || null;
}

router.get("/:orderId", (req, res) => {
  const order = findOrder(req.params.orderId);
  if (!order) {
    return res
      .status(404)
      .json({ error: `Order ${req.params.orderId} was not found.` });
  }
  res.json(order);
});

router.patch("/:orderId", (req, res) => {
  const order = findOrder(req.params.orderId);
  if (!order) {
    return res
      .status(404)
      .json({ error: `Order ${req.params.orderId} was not found.` });
  }
  const { status, delivery_estimate } = req.body || {};
  if (status !== undefined && !VALID_STATUSES.includes(status)) {
    return res.status(400).json({
      error: "Invalid status.",
      details: [`status must be one of: ${VALID_STATUSES.join(", ")}`],
    });
  }
  if (status !== undefined) order.status = status;
  if (delivery_estimate !== undefined) order.delivery_estimate = delivery_estimate;
  res.json(order);
});

module.exports = router;
