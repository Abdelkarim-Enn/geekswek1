const orders = new Map([
  [
    "A104",
    {
      order_id: "A104",
      status: "shipped",
      delivery_estimate: "2026-06-15",
    },
  ],
  [
    "A205",
    {
      order_id: "A205",
      status: "processing",
      delivery_estimate: null,
    },
  ],
  [
    "A407",
    {
      order_id: "A407",
      status: "processing",
      delivery_estimate: null,
    },
  ],
]);

module.exports = orders;
