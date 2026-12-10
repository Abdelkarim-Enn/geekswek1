"""Tests for Week 6 Day 5 — agent-loop exercises 1 to 6.

Run from the assistant folder:

    python -m pytest -q
"""

import re
from types import SimpleNamespace
from unittest.mock import Mock
from urllib import parse

import pytest

import agent
import tools
from agent import run_agent
from scripted import (
    compare_batch_client,
    compare_sequential_client,
    identifier_only_client,
    missing_info_client,
    not_found_client,
    order_only_client,
    order_then_policy_client,
)

FAKE_ORDERS = {
    "A104": {
        "order_id": "A104",
        "status": "shipped",
        "delivery_estimate": "2026-06-15",
    },
    "A205": {
        "order_id": "A205",
        "status": "processing",
        "delivery_estimate": None,
    },
}

FAKE_POLICIES = {
    "shipped": [
        {
            "id": "delivery-delay-shipped",
            "title": "Delivery delay (shipped order)",
            "guidance": "If a shipped order is late, check the tracking page first.",
            "statuses": ["shipped"],
        }
    ],
    "processing": [
        {
            "id": "delivery-delay-processing",
            "title": "Delivery delay (processing order)",
            "guidance": "A processing order has not shipped yet.",
            "statuses": ["processing"],
        }
    ],
}


@pytest.fixture(autouse=True)
def fake_http(monkeypatch):
    """Replace the HTTP transport so tests never need Express running."""
    calls: list[str] = []

    def fake_get_json(url: str) -> dict:
        calls.append(url)
        if "/policies/search" in url:
            query = parse.parse_qs(parse.urlparse(url).query)
            status = (query.get("status", [""])[0]).lower()
            matches = [dict(item) for item in FAKE_POLICIES.get(status, [])]
            return {"query": {"q": None, "status": status or None}, "matches": matches}

        order_id = url.rsplit("/", 1)[-1]
        order = FAKE_ORDERS.get(order_id)
        if order is None:
            raise tools.ToolHTTPError(f"Order {order_id} was not found.", 404)
        return dict(order)

    monkeypatch.setattr(tools, "_http_get_json", fake_get_json)
    return calls


def tool_names(result: dict) -> list[str]:
    return [event["name"] for event in result["trace"] if event["type"] == "tool_call"]


def iterations(result: dict) -> list[int]:
    return [
        event["iteration"]
        for event in result["trace"]
        if event["type"] == "tool_call"
    ]


# ---------------------------------------------------------------------------
# Exercise 1 — Follow a dependent sequence
# ---------------------------------------------------------------------------
def test_dependent_sequence_uses_the_order_status_for_the_policy_search():
    result = run_agent(
        client=order_then_policy_client("A205"),
        model="scripted",
        message="Check order A205, then find the policy relevant to its current status.",
    )

    assert result["status"] == "completed"
    assert result["model_calls"] == 3
    assert result["tool_calls"] == 2
    assert tool_names(result) == ["get_order_status", "search_policy"]

    order_result = result["tool_results"][0]["result"]
    policy_result = result["tool_results"][1]
    assert order_result["status"] == "processing"
    # The policy search input came from the order result, not a guess.
    assert policy_result["input"] == {"status": "processing"}
    assert policy_result["result"]["matches"][0]["statuses"] == ["processing"]

    guidance = policy_result["result"]["matches"][0]["guidance"]
    assert "processing" in result["answer"]
    assert guidance in result["answer"]


# ---------------------------------------------------------------------------
# Exercise 2 — Compare different requests
# ---------------------------------------------------------------------------
def test_where_vs_where_plus_policy_have_different_counts_and_answers():
    where = run_agent(
        client=order_only_client("A104"),
        model="scripted",
        message="Where is order A104?",
    )
    explain = run_agent(
        client=order_then_policy_client("A104"),
        model="scripted",
        message="Check order A104 and explain the relevant delivery-delay guidance.",
    )

    assert (where["model_calls"], where["tool_calls"]) == (2, 1)
    assert tool_names(where) == ["get_order_status"]

    assert (explain["model_calls"], explain["tool_calls"]) == (3, 2)
    assert tool_names(explain) == ["get_order_status", "search_policy"]

    assert where["answer"] != explain["answer"]
    assert "shipped" in where["answer"]
    assert "tracking page" in explain["answer"]


# ---------------------------------------------------------------------------
# Exercise 3 — Test missing information
# ---------------------------------------------------------------------------
def test_missing_information_asks_for_a_reference_without_inventing_one():
    result = run_agent(
        client=missing_info_client(),
        model="scripted",
        message="Check my order and explain what I should do next.",
    )

    assert result["tool_calls"] == 0
    assert result["model_calls"] == 1
    assert "order number" in result["answer"].lower()
    assert re.search(r"[A-Za-z]\d{2,}", result["answer"]) is None


def test_identifier_only_message_does_not_carry_the_earlier_request():
    result = run_agent(
        client=identifier_only_client(),
        model="scripted",
        message="A104",
    )

    assert result["tool_calls"] == 0
    assert "A104" in result["answer"]
    # The earlier "check my order and explain" issue is not present.
    assert "late" not in result["answer"].lower()
    assert "explain" not in result["answer"].lower()


# ---------------------------------------------------------------------------
# Exercise 4 — Test independent calls
# ---------------------------------------------------------------------------
def test_independent_lookups_can_be_batched_in_one_response():
    result = run_agent(
        client=compare_batch_client(),
        model="scripted",
        message="Compare the statuses of orders A104 and A205.",
    )

    assert result["model_calls"] == 2
    assert result["tool_calls"] == 2
    assert iterations(result) == [1, 1]
    first_model_call = next(
        event for event in result["trace"] if event["type"] == "model_call"
    )
    assert first_model_call["tool_requests"] == ["get_order_status", "get_order_status"]


def test_independent_lookups_can_run_across_separate_iterations():
    result = run_agent(
        client=compare_sequential_client(),
        model="scripted",
        message="Compare the statuses of orders A104 and A205.",
    )

    assert result["model_calls"] == 3
    assert result["tool_calls"] == 2
    assert iterations(result) == [1, 2]


# ---------------------------------------------------------------------------
# Exercise 5 — Verify a model-call limit without a live model
# ---------------------------------------------------------------------------
def test_model_call_limit_stops_before_executing_a_tool(fake_http):
    fake_client = Mock()
    fake_client.messages.create.return_value = SimpleNamespace(
        stop_reason="tool_use",
        content=[
            SimpleNamespace(
                type="tool_use",
                id="test_call_1",
                name="get_order_status",
                input={"order_id": "A104"},
            )
        ],
    )

    result = run_agent(
        client=fake_client,
        model="unused-in-this-check",
        message="Where is A104?",
        max_model_calls=1,
    )

    assert result["status"] == "stopped"
    assert result["stop_reason"] == "model_call_limit"
    assert result["tool_calls"] == 0
    assert result["tool_results"] == []
    assert fake_client.messages.create.call_count == 1
    assert fake_http == []


# ---------------------------------------------------------------------------
# Exercise 6 — Inspect a nonexistent order
# ---------------------------------------------------------------------------
def test_nonexistent_order_is_reported_as_not_found_only():
    result = run_agent(
        client=not_found_client("A999"),
        model="scripted",
        message="Check order A999 and explain its delivery status.",
    )

    assert result["tool_calls"] == 1
    lookup = result["tool_results"][0]["result"]
    assert lookup["found"] is False
    assert lookup["order_id"] == "A999"

    answer = result["answer"].lower()
    assert "could not find" in answer
    assert "a999" in answer
    # "not found" must not be reinterpreted as another status.
    assert "canceled" not in answer
    assert "cancelled" not in answer
    assert "delivered" not in answer
