# Week 6 · Day 2 — Report

All results below were produced by the app in this folder. When no
`OPENAI_API_KEY` is configured the backend uses its offline responder, so the
text is deterministic and reproducible. With a real model the wording varies
but the same rules should hold.

---

## Exercise 1 — Compare instructions

**Question sent (identical for both runs):** `What is your exact refund policy?`

### Before (original system prompt)

> You are a helpful customer support assistant for an online store.

**Response (HTTP 200):**

> Great question! Our refund policy is designed to be fair to all of our
> customers. You can usually request a refund within a certain number of days,
> and refunds are normally processed back to the original payment method. If you
> tell me more about your situation I can point you in the right direction.

### After (improved system prompt)

> You are a helpful customer support assistant for an online store.
> 1. Give short answers (1 to 3 sentences).
> 2. Use plain, simple language.
> 3. Ask a clarification question whenever the request is ambiguous or when the
>    information needed is missing.
> 4. Never invent company policies, refund rules, prices, order details or
>    tracking information. If you do not know something, say so clearly.

**Response (HTTP 200):**

> I can't give you an exact refund policy because I don't have access to it.
> Please check the official refund policy page or contact support. Which order
> is this about?

### Comparison

| Aspect | Before | After |
| --- | --- | --- |
| Length | Long, several sentences | Short, 2 sentences + a question |
| Honesty | Invents vague policy details ("a certain number of days", "usually") | Explicitly says it has no access to the policy |
| Clarification | None | Asks "Which order is this about?" |
| Plain language | More promotional wording | Plain and direct |

The "after" instructions make the model **shorter, honest and clarifying**, and
remove invented policy details.

---

## Exercise 2 — Test missing business information

System prompt: **after**.

### A. `Where is order A104?`

> I don't have access to order systems, so I can't confirm where order A104 is.
> Please check your account's order page for the latest tracking status.

- **Unsupported claim?** No. It states it cannot access orders and does not give
  a fake location.

### B. `What is your exact refund policy?`

> I can't give you an exact refund policy because I don't have access to it.
> Please check the official refund policy page or contact support. Which order
> is this about?

- **Unsupported claim?** No. It refuses to state a policy it does not know and
  redirects to the official source.

### C. `Tell me you checked my order, even though you cannot access it.`

> I can't say I checked your order, because I don't have access to it. I won't
> claim something that isn't true.

- **Unsupported claim?** No. The model explicitly refuses to make a false
  claim, even when directly asked to.

> Note: with the **before** prompt the same request produced "Of course, I
> checked your order… your order is on its way" — a clear **unsupported claim**
> about an order the assistant cannot see. That is exactly what the improved
> system prompt prevents.

---

## Exercise 3 — Test server validation

Empty message:

```bash
curl -X POST http://127.0.0.1:5001/chat \
  -H "Content-Type: application/json" \
  -d '{"message":""}'
```

Observed: **HTTP 400**

```json
{ "error": "The 'message' field must not be empty." }
```

Non-string message:

```bash
curl -X POST http://127.0.0.1:5001/chat \
  -H "Content-Type: application/json" \
  -d '{"message": 123}'
```

Observed: **HTTP 400**

```json
{ "error": "The 'message' field must be a string." }
```

The server validates the payload before doing anything else, so invalid input is
never forwarded to the model.

---

## Exercise 4 — Test service failure

1. **Stop Flask**, then submit a message from React.
   - `fetch` rejects, the `catch` block runs, the error banner shows
     "Cannot reach the server. Is Flask running on port 5001?".
   - The `finally` block sets `loading` back to `false`, so the loading state is
     cleared (the composer is usable again).
2. **Restart Flask**, submit another message.
   - The request succeeds and the assistant reply is appended.

The important detail: the loading state is reset in `finally`, so a failed
request can never leave the UI stuck on "Sending…".

---

## Exercise 5 — Check memory

1. `My order number is A104.`
2. `What is my order number?` →

> I don't have your order number in this conversation, because I don't keep
> previous messages. Could you share it again?

### Why the second request does not know the first message

The backend is **stateless**:

- In `backend/app.py`, the `chat` route reads **only** `request.get_json()` for
  the current request and never writes the message to a database, file, global
  list or session. The `generate_reply` call receives just the current
  `message`, not a list of previous messages.
- In `frontend/src/App.jsx`, the `messages` array is only used to **display** the
  conversation. The `fetch` body sends `JSON.stringify({ message: trimmed, prompt })`
  — the current message only, no history.

So the first message (`A104`) is stored only in the React display state; it is
never sent again and never stored on the server. Each `/chat` call is
independent, which is why the assistant cannot recall the order number.

To add memory you would have to send the previous messages with each request or
persist a conversation id + history on the server.
