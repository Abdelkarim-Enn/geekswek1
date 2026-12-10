"""Structured support-request extraction â€” Week 6, Day 3.

Two responsibilities are deliberately separated:

1. **Extraction** (`extract_support`): turns a free-text customer message into
   a ``SupportExtraction`` (a category plus an optional order id). When an LLM
   provider is configured this is done by the model using the system prompt
   built from ``CATEGORY_DEFINITIONS``. Without a provider a deterministic
   offline classifier reproduces the same contract.
2. **Application rules** (`needs_clarification` / `clarification_question`):
   plain Python decides whether the extracted information is complete enough
   or a clarification question must be asked. The model does not make that
   decision on its own.

Run the API with ``python app.py`` and POST to ``/extract``.
"""

from __future__ import annotations

import os
import re
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict

# ---------------------------------------------------------------------------
# Schema
# ---------------------------------------------------------------------------
# The Literal is the single source of truth for the allowed categories. Adding a
# category here is not enough: the prompt definitions, the clarification rules
# and the tests must all be updated too (Exercise 2).
Category = Literal[
    "order_status",
    "return_request",
    "refund_status",
    "payment_issue",
    "other",
]


class SupportExtraction(BaseModel):
    """Structured output of the extraction step.

    ``extra="forbid"`` turns the schema into a strict contract: any key that is
    not declared here (for example ``approved``) raises a ``ValidationError``
    instead of being silently ignored (Exercise 3).
    """

    model_config = ConfigDict(extra="forbid")

    category: Category
    order_id: Optional[str] = None


# ---------------------------------------------------------------------------
# Category definitions used in the extraction prompt
# ---------------------------------------------------------------------------
# "Before" definitions (Exercise 1): short and ambiguous.
BEFORE_CATEGORY_DEFINITIONS: dict[str, str] = {
    "order_status": "Questions about an order.",
    "return_request": "Questions about returning an order.",
    "refund_status": "Questions about refunds.",
    "other": "Anything else.",
}

# "After" definitions: each one states the intent that decides the category and
# calls out the exact confusion it must not fall into.
CATEGORY_DEFINITIONS: dict[str, str] = {
    "order_status": (
        "The customer wants to know where an order or package is, or asks about "
        "its delivery progress or tracking. Use ONLY for tracking/location/"
        "delivery-progress questions. If the customer wants to send something "
        "back, use return_request even when they mention delivery."
    ),
    "return_request": (
        "The customer wants to send back, exchange or cancel an order or item. "
        "The goal is to return/cancel, not merely to track it. Saying that the "
        "order is still being delivered does NOT make this order_status."
    ),
    "refund_status": (
        "The customer already asked for a refund and wants to know whether the "
        "money has arrived or how long it takes. This is about the refund "
        "coming back. If the customer is complaining about being charged, a "
        "failed payment, a double charge or a card problem, use payment_issue "
        "instead."
    ),
    "payment_issue": (
        "The customer reports a problem paying or being charged: a declined or "
        "failed payment, a double charge, a wrong amount charged, or a card/"
        "billing problem. This is NOT about a refund that is already in "
        "progress â€” that is refund_status."
    ),
    "other": (
        "Anything that does not clearly match the categories above, including a "
        "bare identifier with no stated issue."
    ),
}

# Application decision: which categories cannot be answered without an order id.
CATEGORIES_REQUIRING_ORDER_ID: set[str] = {
    "order_status",
    "return_request",
    "refund_status",
    "payment_issue",
}

ORDER_ID_PATTERN = re.compile(r"\b([A-Za-z]\d{2,})\b")


# ---------------------------------------------------------------------------
# Prompt construction
# ---------------------------------------------------------------------------
def build_extraction_prompt(improved: bool = True) -> str:
    """Build the system prompt for the extraction step.

    ``improved=False`` reproduces the vague "before" prompt so the difference
    from Exercise 1 can be demonstrated (and tested).
    """
    definitions = CATEGORY_DEFINITIONS if improved else BEFORE_CATEGORY_DEFINITIONS
    lines = [
        "You extract structured support information from a customer message.",
        "Return ONLY a JSON object with the keys 'category' and 'order_id'.",
        "Choose 'category' from the list below. Use the definition to decide.",
        "",
        "Categories:",
    ]
    for name, definition in definitions.items():
        lines.append(f"- {name}: {definition}")
    lines.extend(
        [
            "",
            "Rules:",
            "- Put an order_id only when an identifier such as A104 appears "
            "literally in the message. Never invent one.",
            "- Use 'other' when no category clearly matches.",
            "- Do not add any keys that are not 'category' or 'order_id'.",
        ]
    )
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Offline classifier (used when no LLM provider is configured)
# ---------------------------------------------------------------------------
_RETURN_WORDS = ("return", "send back", "exchange", "cancel")
_REFUND_WORDS = ("refund",)
_PAYMENT_WORDS = (
    "payment",
    "charged",
    "charge",
    "declined",
    "card",
    "billing",
    "double",
    "failed to pay",
    "pay failed",
)
_ORDER_WORDS = (
    "where",
    "package",
    "parcel",
    "delivery",
    "deliver",
    "tracking",
    "track",
    "late",
    "shipped",
    "shipment",
    "order",
    "arrive",
)


def _classify_improved(text: str) -> str:
    """Intent-first classification that mirrors the explicit definitions."""
    if any(word in text for word in _RETURN_WORDS):
        return "return_request"
    if any(word in text for word in _REFUND_WORDS):
        return "refund_status"
    if any(word in text for word in _PAYMENT_WORDS):
        return "payment_issue"
    if any(word in text for word in _ORDER_WORDS):
        return "order_status"
    return "other"


def _classify_naive(text: str) -> str:
    """The vague "before" behaviour: any mention of an order wins."""
    if any(word in text for word in _REFUND_WORDS):
        return "refund_status"
    if any(word in text for word in ("order", "package", "delivery", "deliver")):
        return "order_status"
    if any(word in text for word in _RETURN_WORDS):
        return "return_request"
    if any(word in text for word in _PAYMENT_WORDS):
        return "payment_issue"
    return "other"


def extract_order_id(text: str) -> Optional[str]:
    match = ORDER_ID_PATTERN.search(text)
    return match.group(1).upper() if match else None


def _offline_extract(message: str, improved: bool) -> SupportExtraction:
    text = message.lower()
    classifier = _classify_improved if improved else _classify_naive
    return SupportExtraction(
        category=classifier(text),
        order_id=extract_order_id(message),
    )


def _llm_extract(message: str, improved: bool) -> SupportExtraction:
    from openai import OpenAI

    client = OpenAI(
        api_key=os.environ["OPENAI_API_KEY"],
        base_url=os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1"),
    )
    completion = client.chat.completions.create(
        model=os.environ.get("OPENAI_MODEL", "gpt-4o-mini"),
        messages=[
            {"role": "system", "content": build_extraction_prompt(improved)},
            {"role": "user", "content": message},
        ],
        temperature=0,
        response_format={"type": "json_object"},
    )
    payload = completion.choices[0].message.content or ""
    return SupportExtraction.model_validate_json(payload)


def extract_support(message: str, improved: bool = True) -> SupportExtraction:
    """Extract category and order id from a customer message.

    Uses the LLM when ``OPENAI_API_KEY`` is set, otherwise the offline
    classifier. Both return the same validated ``SupportExtraction``.
    """
    if os.environ.get("OPENAI_API_KEY"):
        try:
            return _llm_extract(message, improved)
        except Exception:
            # Fall back to the deterministic path so exercises always run.
            return _offline_extract(message, improved)
    return _offline_extract(message, improved)


# ---------------------------------------------------------------------------
# Clarification rules (application side, not the model)
# ---------------------------------------------------------------------------
def needs_clarification(extraction: SupportExtraction) -> bool:
    """Decide whether the extracted information is too incomplete to answer."""
    if extraction.category == "other":
        return True
    return (
        extraction.category in CATEGORIES_REQUIRING_ORDER_ID
        and extraction.order_id is None
    )


def clarification_question(extraction: SupportExtraction) -> Optional[str]:
    """Return the question to ask, or ``None`` when no clarification is needed."""
    if extraction.category == "other":
        return (
            "Could you tell me what you need help with â€” an order, a return, "
            "a refund or a payment?"
        )
    if (
        extraction.category in CATEGORIES_REQUIRING_ORDER_ID
        and extraction.order_id is None
    ):
        return "Could you share the order number so I can look into it?"
    return None


# ---------------------------------------------------------------------------
# Flask API
# ---------------------------------------------------------------------------
try:
    from flask import Flask, jsonify, request
    from flask_cors import CORS
except ImportError:  # pragma: no cover - allows tests without Flask installed
    Flask = None


if Flask is not None:
    app = Flask(__name__)
    CORS(app)

    @app.post("/extract")
    def extract():
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            return jsonify({"error": "Request body must be a JSON object."}), 400
        message = data.get("message")
        if not isinstance(message, str) or not message.strip():
            return jsonify(
                {"error": "The 'message' field must be a non-empty string."}
            ), 400

        extraction = extract_support(message.strip())
        return jsonify(
            {
                "extraction": extraction.model_dump(),
                "requires_clarification": needs_clarification(extraction),
                "clarification_question": clarification_question(extraction),
            }
        )

    @app.get("/health")
    def health():
        return jsonify({"status": "ok"})


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5002, debug=True)
