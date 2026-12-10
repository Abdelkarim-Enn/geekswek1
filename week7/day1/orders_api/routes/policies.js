const express = require("express");

const policies = require("../data/policies");

const router = express.Router();

router.get("/search", (req, res) => {
  const q = String(req.query.q || "").toLowerCase().trim();
  const status = String(req.query.status || "").toLowerCase().trim();

  if (!q && !status) {
    return res.status(400).json({
      error: "Provide at least one search parameter: q or status.",
    });
  }

  const matches = policies.filter((policy) => {
    const statusMatch = status ? policy.statuses.includes(status) : true;
    const haystack = `${policy.title} ${policy.guidance} ${policy.statuses.join(" ")}`.toLowerCase();
    const qMatch = q ? haystack.includes(q) : true;
    return statusMatch && qMatch;
  });

  res.json({ query: { q: q || null, status: status || null }, matches });
});

module.exports = router;
