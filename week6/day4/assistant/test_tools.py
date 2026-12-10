"""Tests for Week 6 Day 4 — tool calling exercises 1 to 5.

Run from the assistant folder:

    python -m pytest -q
"""

import re

import pytest

import tools
from tools import (
    GetOrderStatusArgs,
    TOOL_SCHEMAS,
    answer,
    execute_tool,
)

FAKE_ORDERS = {
    "A104": {
        "order_id": "A104",
        "status": "shipped",
        "delivery_estimate": "2026-06-15",
    },
    "A407": {
        "order_id": "A407",
        "status": "processing",
        "delivery_estimate": None,
    },
}


@pytest.fixture(autouse=True)
def fake_http(monkeypatch):
    """Replace the HTTP transport and record the URLs that were requested."""
    calls: list[str] = []

    def fake_get_json(url: str) -> dict:
        calls.append(url)
        order_id = url.rsplit("/", 1)[-1]
        order = FAKE_ORDERS.get(order_id)
        if order is None:
            raise tools.ToolHTTPError(f"Order {order_id} was not found.", 404)
        return dict(order)

    monkeypatch.setattr(tools, "_http_get_json", fake_get_json)
    return calls


# ---------------------------------------------------------------------------
# Exercise 1 — Inspect an invocation
# ---------------------------------------------------------------------------
def test_invocation_trace_for_check_order_a104():
    call = execute_tool(
        name="get_order_status",
        arguments={"order_id": "A104"},
        user_message="Check order A104.",
    )

    assert call.tool_name == "get_order_status"
    assert call.arguments == {"order_id": "A104"}
    assert call.handler == "_handle_get_order_status"
    assert call.http_method == "GET"
    assert call.http_url == "http://127.0.0.1:3004/orders/A104"
    assert call.http_performed is True
    assert call.result == FAKE_ORDERS["A104"]
    assert call.error is None


def test_result_is_used_in_the_final_answer():
    response = answer("Check order A104.")
    tool_call = response["tool_call"]

    assert tool_call["used_in_answer"] is True
    assert "A104" in response["answer"]
    assert "shipped" in response["answer"]
    assert "2026-06-15" in response["answer"]


# ---------------------------------------------------------------------------
# Exercise 2 — Test missing information
# ---------------------------------------------------------------------------
def test_missing_order_reference_invents_nothing_and_runs_no_tool(fake_http):
    response = answer("Where is my order?")

    assert response["tool_call"] is None
    assert fake_http == []
    assert re.search(r"[A-Za-z]\d{2,}", response["answer"]) is None
    assert "order number" in response["answer"]


# ---------------------------------------------------------------------------
# Exercise 3 — Test validation directly
# ---------------------------------------------------------------------------
def test_integer_order_id_is_rejected_before_http(fake_http):
    call = execute_tool(
        name="get_order_status",
        arguments={"order_id": 104},
        user_message="Where is A104?",
    )

    assert call.error is not None
    assert "Invalid arguments" in call.error
    assert call.handler is None
    assert call.http_url is None
    assert call.http_performed is False
    assert fake_http == []


def test_unknown_tool_is_rejected_before_http(fake_http):
    call = execute_tool(
        name="unknown_operation",
        arguments={},
        user_message="Hello",
    )

    assert call.error is not None
    assert "Unknown tool" in call.error
    assert call.handler is None
    assert call.http_url is None
    assert call.http_performed is False
    assert fake_http == []


# ---------------------------------------------------------------------------
# Exercise 4 — Add a synthetic order
# ---------------------------------------------------------------------------
def test_a407_is_reachable_without_changing_the_schema():
    # The schema still accepts the same operation and argument format.
    assert TOOL_SCHEMAS["get_order_status"]["parameters"]["required"] == ["order_id"]
    assert GetOrderStatusArgs(order_id="A407").order_id == "A407"

    response = answer("Where is order A407?")

    assert response["tool_call"]["result"] == FAKE_ORDERS["A407"]
    assert "A407" in response["answer"]
    assert "processing" in response["answer"]
    assert "No delivery estimate" in response["answer"]


# ---------------------------------------------------------------------------
# Exercise 5 — Change a result
# ---------------------------------------------------------------------------
def test_changed_status_is_reflected_and_no_extra_facts_are_added():
    before = answer("Check order A104.")
    assert "shipped" in before["answer"]

    FAKE_ORDERS["A104"]["status"] = "delivered"
    FAKE_ORDERS["A104"]["delivery_estimate"] = "2026-06-10"

    after = answer("Check order A104.")
    result = after["tool_call"]["result"]

    assert result["status"] == "delivered"
    # The answer is a direct restatement of the tool result, nothing more.
    assert after["answer"] == (
        "Order A104 is delivered. Estimated delivery: 2026-06-10."
    )
