const policies = [
  {
    id: "delivery-delay-shipped",
    statuses: ["shipped"],
    title: "Delivery delay (shipped order)",
    guidance:
      "If a shipped order is late, check the tracking page first. If it has not moved for 48 hours, contact support with the order number.",
  },
  {
    id: "delivery-delay-processing",
    statuses: ["processing"],
    title: "Delivery delay (processing order)",
    guidance:
      "A processing order has not shipped yet. Delivery estimates are not available until it ships. If processing takes more than 2 business days, contact support.",
  },
  {
    id: "delivered-missing",
    statuses: ["delivered"],
    title: "Delivered but not received",
    guidance:
      "If an order is marked delivered but you did not receive it, check the delivery location and contact support within 7 days.",
  },
  {
    id: "cancelled-order",
    statuses: ["cancelled"],
    title: "Cancelled order",
    guidance:
      "A cancelled order will not be delivered. If you did not request the cancellation, contact support.",
  },
];

module.exports = policies;
