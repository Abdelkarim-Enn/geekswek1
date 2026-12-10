# Week 6 · Day 4 — Report

Results below were produced by `python demo.py` against the real Express orders
API (`cd orders_api && npm start`) and by `python -m pytest -q` in
`assistant/` (7 tests, all passing).

---

## Exercise 1 — Inspect an invocation

**Submitted:** `Check order A104.`

| Item | Value |
| --- | --- |
| Tool name | `get_order_status` |
| Arguments | `{"order_id": "A104"}` |
| Handler that executed | `_handle_get_order_status` |
| HTTP endpoint called | `GET http://127.0.0.1:3004/orders/A104` |
| Result used in final answer | `{"order_id": "A104", "status": "shipped", "delivery_estimate": "2026-06-15"}` |

**Final answer:**

> Order A104 is shipped. Estimated delivery: 2026-06-15.

The flow is: `answer()` detects `A104`, calls `execute_tool("get_order_status",
{"order_id": "A104"}, ...)`, the registry validates the arguments, the handler
builds the URL and performs one `GET`, Express runs the `GET /orders/:orderId`
route, and the answer template restates only `status` and `delivery_estimate`
from the returned JSON. Nothing else from the result is used or added.

---

## Exercise 2 — Test missing information

**Submitted:** `Where is my order?`

| Item | Value |
| --- | --- |
| Tool ran | **None** (`tool_call = None`) |
| HTTP request | **None** |
| Order reference invented | **No** |

**Final answer:**

> I can look up the order for you, but I need the order number. Could you share
> it?

`answer()` only calls the tool when `ORDER_ID_PATTERN` (`\b[A-Za-z]\d{2,}\b`)
matches an identifier in the message. `Where is my order?` contains none, so no
tool is invoked, no endpoint is called, and the reply asks for the order number
instead of guessing `A104` or any other value.

---

## Exercise 3 — Test validation directly

### `order_id` sent as an integer

```python
execute_tool(
    name="get_order_status",
    arguments={"order_id": 104},
    user_message="Where is A104?",
)
```

Observed:

```
handler        : None
HTTP           : None
http_performed : False
error          : Invalid arguments for tool 'get_order_status':
                 order_id: Input should be a valid string.
                 The handler was not called, so no HTTP request was made.
```

`GetOrderStatusArgs.order_id` is a `str` with `strict=True`, and the model uses
`extra="forbid"`. Pydantic rejects the integer before the handler is reached.

### Unknown tool

```python
execute_tool(
    name="unknown_operation",
    arguments={},
    user_message="Hello",
)
```

Observed:

```
handler        : None
HTTP           : None
http_performed : False
error          : Unknown tool 'unknown_operation'. No handler is registered,
                 so no HTTP request was made.
```

### Why neither makes an HTTP request

`execute_tool` does three things in order:

1. Looks the name up in `ARGUMENT_MODELS` / `HANDLERS`. If either is missing, it
   returns an error immediately (unknown tool).
2. Validates `arguments` with the matching Pydantic model. On failure it returns
   an error immediately (invalid arguments).
3. Only then calls the handler inside a `try`. The handler is the **only** place
   that builds the URL and calls `_http_get_json`.

Step 1 or step 2 failing means step 3 never runs, so the HTTP method and URL stay
`None` and `http_performed` is `False`. Bad input can never hit Express.

---

## Exercise 4 — Add a synthetic order

`orders_api/data/orders.js` now contains:

```js
"A407": {
  order_id: "A407",
  status: "processing",
  delivery_estimate: null,
},
```

**Submitted:** `Where is order A407?`

| Item | Value |
| --- | --- |
| Tool name | `get_order_status` |
| Arguments | `{"order_id": "A407"}` |
| HTTP endpoint called | `GET http://127.0.0.1:3004/orders/A407` |
| Result | `{"order_id": "A407", "status": "processing", "delivery_estimate": null}` |

**Final answer:**

> Order A407 is processing. No delivery estimate is available yet.

No change to the tool schema was needed: the operation is still
`get_order_status` and the argument is still a string `order_id`. The registry,
handler and answer template are unchanged; only the data in Express grew. A
`null` estimate correctly produces "No delivery estimate is available yet"
instead of an invented date.

---

## Exercise 5 — Change a result

### Before

```
result : {"order_id": "A104", "status": "shipped", "delivery_estimate": "2026-06-15"}
answer : Order A104 is shipped. Estimated delivery: 2026-06-15.
```

### Change

```
PATCH /orders/A104 {"status": "delivered", "delivery_estimate": "2026-06-10"}
-> {"order_id": "A104", "status": "delivered", "delivery_estimate": "2026-06-10"}
```

### After

```
result : {"order_id": "A104", "status": "delivered", "delivery_estimate": "2026-06-10"}
answer : Order A104 is delivered. Estimated delivery: 2026-06-10.
```

The next answer changes because it is built from the **fresh tool result**, not
from memory. It adds no facts the API did not provide: the template reads only
`order_id`, `status` and `delivery_estimate`. There is no carrier, location,
reason for delay or refund promise in the answer, because none of those fields
exist in the API response.

The demo restores `A104` to `shipped` / `2026-06-15` at the end, and
`test_changed_status_is_reflected_and_no_extra_facts_are_added` asserts that the
answer equals exactly
`"Order A104 is delivered. Estimated delivery: 2026-06-10."`
