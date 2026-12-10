# Week 7 · Day 1 — Report (conversation memory)

Verified with `python -m pytest -q` (7 passed) and `python demo.py` in
`week7/day1/backend`. The demo uses a temp SQLite DB and a fake orders API so the
results are reproducible (same logic as the real Flask + Express stack).

---

## Exercise 1 — Continue a request

1. `My order number is A104.` → stored; assistant: “Thanks. I have order A104…”
   (no tool needed).
2. `Check its current status.` → agent receives the stored history, resolves
   `A104` from context, calls `get_order_status({"order_id":"A104"})`.

Tool trace: `[('get_order_status', {'order_id': 'A104'})]`  
Answer: `Order A104 is currently shipped. Estimated delivery: 2026-06-15.`  
(matches the API result).

- Earlier order reference available: **yes** (loaded from SQLite as history).
- Order tool executed: **yes**.
- Answer matches API result: **yes**.

## Exercise 2 — Use a follow-up question

`What should I do if it arrives late?` (same conversation)

The agent connects “it/arrives late” to the retained A104/shipped context,
re-checks status, then fetches policy:
`[('get_order_status', {'order_id': 'A104'}), ('search_policy', {'status': 'shipped', 'q': 'delivery delay late'})]`

Answer includes the current status + guidance: “If a shipped order is late, check
tracking first.” (from the policy tool result).

## Exercise 3 — Refresh the browser

Frontend keeps `conversation_id` in `localStorage` (`week7day1_conversation_id`).
On load/refresh it `GET /conversations/:id` (with `X-User-Id`) and renders the
stored transcript. Posting a new message sends the same `conversation_id`, so it
continues the same conversation.

- Conversation ID restored: yes (localStorage).
- Transcript loads from server: yes (`/conversations/:id`, SQLite).
- New message continues same conversation: yes.

## Exercise 4 — Restart Flask

History is stored in `backend/chat.db` (SQLite on disk), not in Python memory.
`init_db()` is idempotent. Demo proof: after `init_db()` (“restart”) the same
conversation is loaded with all 6 stored messages.

## Exercise 5 — Test a fresh conversation

New conversation, ask `What is my order number?` with empty history:
- tools: `[]`
- answer: `I don't know your order number. Could you share it?`
- no `A104` leaked. A fresh conversation never receives the old conversation’s
  messages (different `conversation_id`, loaded by id).

## Exercise 6 — Verify ownership directly

```python
conversation_id = create_conversation("owner-a")
load_conversation(conversation_id, "owner-b")  # -> ConversationNotFound
```

Result: `Access denied through the ownership query.`

Ownership is enforced inside the SQL (`WHERE id=? AND owner_id=?`) in
`memory.py:load_conversation` / `add_message`, not by post-filtering.

## Exercise 7 — Check freshness

1. `Check its current status again.` → tool returns `shipped` → answer “shipped”.
2. Change synthetic status to `delivered` (simulates Express change/restart).
3. `Check its current status again.` → tool called again, returns `delivered` →
   answer “delivered” (no “shipped”).

The agent re-calls `get_order_status` on status questions; it does not trust the
remembered assistant text.

## Exercise 8 — Inspect context trimming

After 6 completed turns (12 stored messages), asking another question with
`context_turns=4`:

- `history_messages_total = 12` (stored in SQLite)
- `history_messages_sent = 8` (last 4 turns = 8 messages)
- `history_messages_trimmed = 4` (oldest 4 messages / 2 turns not sent)

**Stored:** all 12 messages (full transcript in SQLite, shown on reload).  
**Sent to the model:** only the last 8 messages (turns 3–6: `msg-3..reply-6`).  
**Dropped from model context:** the oldest 4 messages (turns 1–2). They remain in
storage but are not included in the agent prompt, which bounds context size.

(Implementation: `retained = history[-(context_turns * 2):]` in `agent.py`.)
