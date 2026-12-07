const express = require("express");
const router = express.Router();

// List of available emojis
const emojis = ["😀", "🎉", "🌟", "🎈", "👋"];

function escapeHtml(value) {
  return String(value)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

function page(title, content) {
  return `<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>${title}</title>
    <style>
      :root {
        color-scheme: light;
      }

      body {
        font-family: "Segoe UI", Arial, sans-serif;
        background: linear-gradient(135deg, #eef2ff, #fdf2f8);
        color: #1f2937;
        min-height: 100vh;
        margin: 0;
        display: grid;
        place-items: center;
        padding: 2rem;
      }

      main {
        width: 100%;
        max-width: 420px;
        background: #ffffff;
        padding: 2rem;
        border-radius: 16px;
        box-shadow: 0 18px 40px rgba(79, 70, 229, 0.15);
        text-align: center;
      }

      h1 {
        margin-top: 0;
        font-size: 1.6rem;
      }

      form {
        display: grid;
        gap: 1rem;
        text-align: left;
      }

      label {
        display: grid;
        gap: 0.35rem;
        font-weight: 600;
        color: #374151;
      }

      input,
      select {
        padding: 0.65rem 0.75rem;
        border: 1px solid #d1d5db;
        border-radius: 10px;
        font-size: 1rem;
      }

      input:focus,
      select:focus {
        outline: 2px solid #6366f1;
        border-color: transparent;
      }

      button {
        padding: 0.75rem 1rem;
        border: 0;
        border-radius: 10px;
        background: #4f46e5;
        color: #ffffff;
        font-size: 1rem;
        font-weight: 600;
        cursor: pointer;
        transition: background 0.15s ease;
      }

      button:hover {
        background: #4338ca;
      }

      .emoji {
        font-size: 5rem;
        line-height: 1;
        margin: 0.5rem 0;
      }

      .error {
        color: #b91c1c;
        background: #fef2f2;
        border: 1px solid #fecaca;
        border-radius: 10px;
        padding: 0.75rem;
      }

      a {
        display: inline-block;
        margin-top: 1.25rem;
        color: #4f46e5;
        font-weight: 600;
        text-decoration: none;
      }

      a:hover {
        text-decoration: underline;
      }
    </style>
  </head>
  <body>
    <main>
      ${content}
    </main>
  </body>
</html>`;
}

function renderForm() {
  const options = emojis
    .map((emoji) => `<option value="${emoji}">${emoji}</option>`)
    .join("");

  return page(
    "Emoji Greeting",
    `<h1>Emoji Greeting App</h1>
      <form action="/greet" method="POST">
        <label>
          Your name
          <input type="text" name="name" placeholder="Ada Lovelace" required />
        </label>
        <label>
          Choose an emoji
          <select name="emoji">${options}</select>
        </label>
        <button type="submit">Greet me</button>
      </form>`
  );
}

router.get("/", (req, res) => {
  res.send(renderForm());
});

router.post("/greet", (req, res) => {
  const name = typeof req.body.name === "string" ? req.body.name.trim() : "";
  const selected = req.body.emoji;
  const emoji = emojis.includes(selected) ? selected : emojis[0];

  if (!name) {
    return res.status(400).send(
      page(
        "Missing name",
        `<h1>Oops!</h1>
          <p class="error">Please enter your name before greeting.</p>
          <a href="/">&larr; Back to the form</a>`
      )
    );
  }

  res.send(
    page(
      "Your greeting",
      `<h1>Hello, ${escapeHtml(name)}!</h1>
        <div class="emoji">${emoji}</div>
        <p>Have a wonderful day. ${emoji}</p>
        <a href="/">&larr; Greet someone else</a>`
    )
  );
});

module.exports = router;
