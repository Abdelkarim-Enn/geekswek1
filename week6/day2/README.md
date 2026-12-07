# Week 6 · Day 2 — Practical exercises: testing a chat assistant

This folder contains a small, self-contained **Flask + React** chat demo used to
run the five practical exercises about system prompts, missing information,
server validation, service failures and conversation memory.

```
week6/day2/
├── backend/          Flask API (POST /chat, GET /health)
│   ├── app.py
│   └── requirements.txt
├── frontend/         React (Vite) chat interface
│   └── src/App.jsx
└── REPORT.md         Results and analysis for Exercises 1 → 5
```

## Run the backend

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate        # Windows
pip install -r requirements.txt
python app.py                 # http://127.0.0.1:5001
```

No API key is required: without `OPENAI_API_KEY` the backend uses a small
deterministic offline responder so every exercise works offline. If you set
`OPENAI_API_KEY` (and optionally `OPENAI_BASE_URL`, `OPENAI_MODEL`) the backend
calls a real model with the selected system prompt instead.

## Run the frontend

```bash
cd frontend
npm install
npm run dev                   # http://127.0.0.1:5173
```

The header has a `System prompt: before / after` switch so you can compare the
responses in Exercise 1 without editing code.

## Key behaviours implemented

- `POST /chat` accepts `{ "message": string, "prompt": "before" | "after" }`.
- Rejects non-JSON bodies, missing `message`, non-string `message` and empty
  `message` with **HTTP 400** and a JSON `{ "error": ... }` body.
- Returns **HTTP 502** with a JSON error if the assistant service fails.
- Stateless: it never stores messages, so later requests cannot see earlier
  ones (Exercise 5).

See `REPORT.md` for the full write-up of each exercise.
