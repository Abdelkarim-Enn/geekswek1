const express = require("express");

const router = express.Router();

// Homepage
router.get("/", (req, res) => {
  res.send("<h1>Welcome to the Homepage</h1>");
});

// About page
router.get("/about", (req, res) => {
  res.send("<h1>About Us</h1><p>This page is served by an express.Router.</p>");
});

module.exports = router;
