# Week 6 · Day 3 — Report

All results below come from `python demo.py` and `python -m pytest -q` (18
tests, all passing) in `week6/day3/backend`. Without an `OPENAI_API_KEY` the
backend uses a deterministic offline classifier that follows the same contract
as the prompt, so the output is reproducible.

---

## Exercise 1 — Improve category definitions

### The confusing messages

| Message | Category we decided | Why |
| --- | --- | --- |
| `Can I return an order that is still being delivered?` | `return_request` | The customer's goal is to **send something back**. "Still being delivered" is context about the order, not a tracking question. |
| `My refund has not arrived.` | `refund_status` | The customer is waiting for **money back**. It is not a payment/charge problem, so it must not become `payment_issue`. |

### Making the definitions explicit

The vague "before" definitions were:

```
order_status:   Questions about an order.
return_request: Questions about returning an order.
refund_status:  Questions about refunds.
other:          Anything else.
```

They only describe the *topic*, so any message that mentions both an order and
delivery is a coin flip. The improved definitions state the **intent** that
decides the category and name the specific confusion to avoid:

```
order_status:   ... knows where an order is / delivery progress / tracking.
                Use ONLY for tracking questions. If the customer wants to send
                something back, use return_request even when they mention delivery.
return_request: ... wants to send back, exchange or cancel.
                Saying the order is still being delivered does NOT make this
                order_status.
refund_status:  ... the money coming back. Charged / failed payment / double
                charge / card problem -> payment_issue instead.
payment_issue:  ... declining, failed, double or wrong charge, billing.
                NOT a refund already in progress (that is refund_status).
other:          ... including a bare identifier with no stated issue.
```

### Rechecking earlier examples after the prompt change

| Message | Before prompt | Improved prompt |
| --- | --- | --- |
| `Can I return an order that is still being delivered?` | `order_status` (wrong) | `return_request` (correct) |
| `My refund has not arrived.` | `refund_status` | `refund_status` (still correct) |
| `Where is my package?` | `order_status` | `order_status` (still correct) |
| `My package is late.` | `order_status` | `order_status` (still correct) |

The change is tested by
`test_vague_before_prompt_misclassifies_the_return_question` and
`test_earlier_examples_still_classify_correctly_after_prompt_change`, so the old
behaviour cannot silently come back.

Both confusing messages still lack an order id, so even with the correct
category the application asks for the order number.

---

## Exercise 2 — Add `payment_issue`

Adding a category means updating **four** places, not just the prompt:

1. **Python `Literal`** in `app.py`:
   `Category = Literal["order_status", "return_request", "refund_status", "payment_issue", "other"]`
2. **Prompt definitions** (`CATEGORY_DEFINITIONS`) so the model can choose it and
   knows how it differs from `refund_status`.
3. **Clarification rules**: `payment_issue` was added to
   `CATEGORIES_REQUIRING_ORDER_ID`, so a charge problem without an order id asks
   for it.
4. **Test messages** in `test_extraction.py`:
   - `I was charged twice for order A104.` -> `payment_issue`, `A104`, no clarification
   - `My card was declined when I tried to pay.` -> `payment_issue`, needs the order id
   - `The payment failed but the money left my account.` -> `payment_issue`
   - `I have a billing problem with order A104.` -> `payment_issue`

A guard test (`test_refund_is_still_not_payment_issue`) makes sure the new
category does not steal the refund case. The schema, prompt and rules now agree:
the Literal contains `payment_issue`, the prompt contains `payment_issue`, and
the clarification set contains `payment_issue`.

---

## Exercise 3 — Demonstrate validation

```python
SupportExtraction.model_validate({
    "category": "order_status",
    "order_id": "A104",
    "approved": True,
})
```

Result:

```
1 validation error for SupportExtraction
approved
  Extra inputs are not permitted [type=extra_forbidden, input_value=True, input_type=bool]
```

**Why the extra field is rejected.** `SupportExtraction` declares only
`category` and `order_id`, and sets `model_config = ConfigDict(extra="forbid")`.
Pydantic's default is `extra="ignore"`, which would silently drop `approved`.
By forbidding extras the model becomes a strict contract: any key that is not
part of the schema raises `ValidationError` with type `extra_forbidden`.

This matters because `approved` is a business decision. If extra fields were
ignored, a caller (or a model) could send `approved=True` and believe an
approval happened while the application never read it. Forbidding extras fails
loudly instead of pretending the object is valid.

---

## Exercise 4 — Check absent information

| Message | category | order_id | `requires_clarification` |
| --- | --- | --- | --- |
| `Where is my package?` | `order_status` | `None` | `True` |
| `Where is order A104?` | `order_status` | `A104` | `False` |

`Where is my package?` asks a valid tracking question but gives no order to look
up. `Where is order A104?` contains the same question plus the identifier.

**Which part does what:**

- **Extraction** (`extract_support` with the system prompt) reads the message
  and fills the schema: it picks `order_status` and copies the order id if one
  appears. It never invents an id.
- **Application rules** (`needs_clarification`) receive the
  `SupportExtraction` and decide whether the extracted data is complete. For
  categories in `CATEGORIES_REQUIRING_ORDER_ID`, a missing `order_id` means a
  clarification question is required. `clarification_question` supplies the
  text: "Could you share the order number so I can look into it?"

So the model handles language understanding and the application handles the
completeness decision. That keeps the rule deterministic and testable.

---

## Exercise 5 — Check conversation limits

Sequence:

1. `My package is late.` -> `order_status`, `order_id = None`, clarification asked.
2. `A104` -> `order_id = A104` but `category = other`, clarification asked.

The second request only contains an identifier. It does not repeat the issue
("late package"), so the system cannot tell what `A104` refers to. Because
`extract_support` only sees the current message, it returns `other`, and
`needs_clarification` returns `True` with the generic question:

> Could you tell me what you need help with — an order, a return, a refund or a
> payment?

Resubmitting the complete message:

3. `My package A104 is late.` -> `order_status`, `order_id = A104`, no
   clarification needed.

This is the same stateless limitation as Day 2: each call to `/extract` carries
one message and no history. Later, conversation history (or a conversation id
stored server-side) would let a short follow-up such as `A104` be merged with
the earlier `My package is late.` before extraction. With that history the
second message could become `order_status` + `A104` and be answered without
asking again. Until then, the safe behaviour is to ask for the missing issue
instead of guessing.
