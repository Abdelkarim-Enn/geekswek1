"""Tests for Week 6 Day 3 — Exercises 1 to 5.

Run from the backend folder:

    python -m pytest -q
"""

from typing import get_args

import pytest
from pydantic import ValidationError

from app import (
    Category,
    SupportExtraction,
    build_extraction_prompt,
    clarification_question,
    extract_support,
    needs_clarification,
)


# ---------------------------------------------------------------------------
# Exercise 1 — Improve category definitions
# ---------------------------------------------------------------------------
def test_return_question_is_not_confused_with_order_status():
    extraction = extract_support(
        "Can I return an order that is still being delivered?"
    )
    assert extraction.category == "return_request"
    assert extraction.order_id is None
    assert needs_clarification(extraction)


def test_refund_not_arrived_is_refund_status_not_payment_issue():
    extraction = extract_support("My refund has not arrived.")
    assert extraction.category == "refund_status"
    assert needs_clarification(extraction)


def test_vague_before_prompt_misclassifies_the_return_question():
    # Proves the definition change actually matters.
    before = extract_support(
        "Can I return an order that is still being delivered?", improved=False
    )
    after = extract_support(
        "Can I return an order that is still being delivered?", improved=True
    )
    assert before.category == "order_status"
    assert after.category == "return_request"


def test_earlier_examples_still_classify_correctly_after_prompt_change():
    assert extract_support("Where is my package?").category == "order_status"
    assert extract_support("My refund has not arrived.").category == "refund_status"


# ---------------------------------------------------------------------------
# Exercise 2 — Add payment_issue everywhere
# ---------------------------------------------------------------------------
def test_payment_issue_is_in_the_python_literal():
    assert "payment_issue" in get_args(Category)


def test_payment_issue_is_in_the_prompt_definitions():
    assert "payment_issue" in build_extraction_prompt()
    assert "declined" in build_extraction_prompt()


def test_payment_issue_is_part_of_the_clarification_rules():
    extraction = extract_support("My card payment failed.")
    assert extraction.category == "payment_issue"
    assert extraction.order_id is None
    assert needs_clarification(extraction)


@pytest.mark.parametrize(
    "message",
    [
        "I was charged twice for order A104.",
        "My card was declined when I tried to pay.",
        "The payment failed but the money left my account.",
        "I have a billing problem with order A104.",
    ],
)
def test_payment_issue_test_messages(message):
    assert extract_support(message).category == "payment_issue"


def test_refund_is_still_not_payment_issue():
    assert extract_support("My refund has not arrived.").category == "refund_status"


# ---------------------------------------------------------------------------
# Exercise 3 — Demonstrate validation
# ---------------------------------------------------------------------------
def test_extra_field_is_rejected():
    with pytest.raises(ValidationError) as excinfo:
        SupportExtraction.model_validate(
            {
                "category": "order_status",
                "order_id": "A104",
                "approved": True,
            }
        )
    text = str(excinfo.value)
    assert "approved" in text
    assert "extra_forbidden" in text


def test_valid_object_is_accepted():
    extraction = SupportExtraction.model_validate(
        {"category": "order_status", "order_id": "A104"}
    )
    assert extraction.category == "order_status"
    assert extraction.order_id == "A104"


# ---------------------------------------------------------------------------
# Exercise 4 — Check absent information
# ---------------------------------------------------------------------------
def test_missing_order_id_triggers_clarification():
    extraction = extract_support("Where is my package?")
    assert extraction.category == "order_status"
    assert extraction.order_id is None
    assert needs_clarification(extraction) is True
    assert clarification_question(extraction) == (
        "Could you share the order number so I can look into it?"
    )


def test_present_order_id_needs_no_clarification():
    extraction = extract_support("Where is order A104?")
    assert extraction.category == "order_status"
    assert extraction.order_id == "A104"
    assert needs_clarification(extraction) is False
    assert clarification_question(extraction) is None


# ---------------------------------------------------------------------------
# Exercise 5 — Check conversation limits
# ---------------------------------------------------------------------------
def test_identifier_alone_loses_the_issue():
    first = extract_support("My package is late.")
    assert first.category == "order_status"
    assert first.order_id is None

    second = extract_support("A104")
    assert second.category == "other"
    assert second.order_id == "A104"
    # The category (the issue) is gone, so the app must ask again.
    assert needs_clarification(second) is True


def test_complete_message_is_understood():
    extraction = extract_support("My package A104 is late.")
    assert extraction.category == "order_status"
    assert extraction.order_id == "A104"
    assert needs_clarification(extraction) is False
