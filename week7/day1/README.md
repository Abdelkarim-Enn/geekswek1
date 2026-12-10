# Week 7 · Day 1 — Conversation memory (Flask + React + SQLite)

Adds server-side conversation memory to the Day 5 agent loop.

```
week7/day1/
├── orders_api/          Express orders/policy API (port 3005)
├── backend/             Flask + SQLite + agent loop (port 5003)
│   ├── app.py           POST /chat, GET /conversations/:id
│   ├── memory.py        SQLite store (ownership enforced in queries)
│   ├── agent.py         tool loop + context trimming (last 4 turns)
│   ├── tools.py         validated tool execution (HTTP only in handlers)
│   ├── test_memory_agent.py
│   └── demo.py          reproducible run of Exercises 1-8
└── frontend/            React chat (Vite)
```

## Run

```bash
# 1) Orders API
cd orders_api && npm install && npm start

# 2) Backend
cd backend
python -m venv .venv && .venv\Scripts\activate
pip install -r requirements.txt
python app.py                  # http://127.0.0.1:5003

# 3) Frontend
cd frontend && npm install && npm run dev
```

## Tests / demo

```bash
cd backend
python -m pytest -q            # 7 passed
python demo.py                 # prints Exercises 1-8
```

## Manual ownership check (Exercise 6)

```python
from memory import ConversationNotFound, create_conversation, init_db, load_conversation
init_db()
conversation_id = create_conversation("owner-a")
try:
    load_conversation(conversation_id, "owner-b")
except ConversationNotFound:
    print("Access denied through the ownership query.")
```

## Notes

- History is stored in SQLite (`chat.db`), not browser memory.
- Ownership is enforced by `WHERE id=? AND owner_id=?` (returns 404 on mismatch).
- Only the last 4 completed turns are sent to the agent; full history stays in DB.
- Status questions always re-call `get_order_status` (no stale-status guessing).
- `X-User-Id` header is a local demo identity only.
