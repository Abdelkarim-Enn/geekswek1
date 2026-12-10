# Week 6 · Day 5 — Report

Results below come from `python demo.py` against the Express API on port 3005
and from `python -m pytest -q` in `assistant/` (8 tests, all passing). Every
scenario uses a scripted client, so no live model is needed and the output is
reproducible.

---

## Exercise 1 — Follow a dependent sequence

**Submitted:** `Check order A205, then find the policy relevant to its current status.`

| Check | Result |
| --- | --- |
| Order lookup ran | `get_order_status` with `{"order_id": "A205"}` |
| Result reported processing | `{"found": true, "order_id": "A205", "status": "processing", "delivery_estimate": null}` |
| Policy search used relevant information | `search_policy` was called with `{"status": "processing"}` — the value came from the order result |
| Final answer agrees with both | Yes (below) |

**Final answer:**

> Order A205 is processing (delivery estimate: no estimate). Guidance: A
> processing order has not shipped yet. Delivery estimates are not available
> until it ships. If processing takes more than 2 business days, contact
> support.

Trace: model call 1 requested `get_order_status`; model call 2 requested
`search_policy` using the status from result 1; model call 3 produced the final
answer. Counts: 3 model calls, 2 tool calls.

---

## Exercise 2 — Compare different requests

### `Where is order A104?`

| Metric | Value |
| --- | --- |
| Model calls | 2 |
| Tool calls | 1 |
| Tool selection | `get_order_status` |
| Final answer | Order A104 is shipped. Estimated delivery: 2026-06-15. |

### `Check order A104 and explain the relevant delivery-delay guidance.`

| Metric | Value |
| --- | --- |
| Model calls | 3 |
| Tool calls | 2 |
| Tool selection | `get_order_status`, then `search_policy` |
| Final answer | Order A104 is shipped (delivery estimate: 2026-06-15). Guidance: If a shipped order is late, check the tracking page first. If it has not moved for 48 hours, contact support with the order number. |

The second request needs the order status **and** a policy, so it takes one more
model call and one more tool. These counts describe this scripted run only: a
real model may batch tool calls, skip the policy search or take extra turns, so
they must not be hard-coded as guaranteed.

---

## Exercise 3 — Test missing information

**Submitted:** `Check my order and explain what I should do next.`

| Metric | Value |
| --- | --- |
| Tool calls | 0 |
| Model calls | 1 |
| Final answer | I can help with that, but I need an order number first. Could you share the order reference? |

No order id is present, so no lookup runs and no reference is invented.

**Follow-up `A104`:** in this implementation each request is independent. A later
message that contains only `A104` does not include the earlier request, so the
assistant replies:

> I have the reference A104. What would you like me to check about it?

It does not silently attach "check my order and explain what I should do next".
Conversation history (sending prior messages, or a stored conversation id) would
be required for that.

---

## Exercise 4 — Test independent calls

**Submitted:** `Compare the statuses of orders A104 and A205.`

The trace decides which pattern happened. In the scripted run the model requested
both lookups in the **same** response:

| Pattern | Model calls | Tool calls | Tool-call iterations |
| --- | --- | --- | --- |
| Batched in one response | 2 | 2 | `[1, 1]` |
| Across separate iterations | 3 | 2 | `[1, 2]` |

Batched trace: the first `model_call` event lists
`tool_requests == ["get_order_status", "get_order_status"]`, and both
`tool_call` events share `iteration == 1`. The sequential variant has the two
`tool_call` events on iterations 1 and 2. Both produce
`Order A104 is shipped. Order A205 is processing.`

---

## Exercise 5 — Verify a model-call limit without a live model

Using the provided scripted `Mock` that always requests a tool:

```
status      : stopped
stop_reason : model_call_limit
tool_calls  : 0
```

The first (and only allowed) model call returns `stop_reason == "tool_use"`.
`run_agent` then checks the budget: `model_calls == max_model_calls == 1`, so
there is no model call left to interpret a tool result. It stops **before**
executing the tool, which is why `tool_calls` is `0` and `tool_results` is empty.
The Mock was called exactly once. This verifies application control flow
independently of model behaviour.

---

## Exercise 6 — Inspect a nonexistent order

**Submitted:** `Check order A999 and explain its delivery status.`

Lookup result:

```json
{ "found": false, "order_id": "A999", "message": "No matching order was found." }
```

**Final answer:**

> I could not find order A999. No matching order exists, so I cannot confirm a
> shipping or delivery status.

The `404` from `GET /orders/A999` is converted by the agent into a structured
`found: false` result. The answer reports that the order was not found and does
not reinterpret "not found" as `cancelled` or `delivered`. The test asserts the
answer contains "could not find" and none of `canceled`, `cancelled` or
`delivered`.
