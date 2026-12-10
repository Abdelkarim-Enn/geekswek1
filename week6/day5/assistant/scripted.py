"""Scripted 'model' responses for the Week 6 Day 5 exercises.

These clients behave like a well-trained model would for each scenario: they
inspect the conversation so far and decide the next tool call or final answer.
They let us verify the agent loop deterministically, with no live model.

Each step is either a response object or a callable ``step(messages)`` that
returns one.
"""

from __future__ import annotations

import json
from types import SimpleNamespace
from typing import Any, Callable


def tool_use_response(*calls: tuple[str, str, dict[str, Any]]) -> SimpleNamespace:
    """Build an Anthropic-style response that requests one or more tools."""
    blocks = [
        SimpleNamespace(type="tool_use", id=call_id, name=name, input=payload)
        for call_id, name, payload in calls
    ]
    return SimpleNamespace(stop_reason="tool_use", content=blocks)


def text_response(text: str) -> SimpleNamespace:
    return SimpleNamespace(
        stop_reason="end_turn",
        content=[SimpleNamespace(type="text", text=text)],
    )


def all_tool_results(messages: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Collect every tool_result value from the conversation, in order."""
    values: list[dict[str, Any]] = []
    for message in messages:
        if message.get("role") != "user" or not isinstance(message.get("content"), list):
            continue
        for block in message["content"]:
            if isinstance(block, dict) and block.get("type") == "tool_result":
                values.append(json.loads(block["content"]))
    return values


class ScriptedClient:
    """Minimal stand-in for the Anthropic client."""

    def __init__(self, *steps: Any) -> None:
        self._steps = list(steps)
        self.calls: list[dict[str, Any]] = []
        self.messages = SimpleNamespace(create=self._create)

    def _create(self, **kwargs: Any) -> SimpleNamespace:
        self.calls.append(kwargs)
        if not self._steps:
            raise RuntimeError("ScriptedClient ran out of scripted responses.")
        step = self._steps.pop(0)
        if callable(step):
            return step(kwargs.get("messages", []))
        return step


# ---------------------------------------------------------------------------
# Scenario builders
# ---------------------------------------------------------------------------
def order_only_client(order_id: str) -> ScriptedClient:
    """Answer a pure 'where is' question with one order lookup."""

    def first(messages: list[dict[str, Any]]) -> SimpleNamespace:
        return tool_use_response(("call_1", "get_order_status", {"order_id": order_id}))

    def second(messages: list[dict[str, Any]]) -> SimpleNamespace:
        order = all_tool_results(messages)[0]
        if not order.get("found"):
            return text_response(
                f"I could not find order {order.get('order_id', order_id)}."
            )
        estimate = order.get("delivery_estimate") or "no estimate"
        return text_response(
            f"Order {order['order_id']} is {order['status']}. "
            f"Estimated delivery: {estimate}."
        )

    return ScriptedClient(first, second)


def order_then_policy_client(order_id: str) -> ScriptedClient:
    """Look up the order, then search policy using the returned status."""

    def first(messages: list[dict[str, Any]]) -> SimpleNamespace:
        return tool_use_response(("call_1", "get_order_status", {"order_id": order_id}))

    def second(messages: list[dict[str, Any]]) -> SimpleNamespace:
        order = all_tool_results(messages)[0]
        # The policy query is derived from the actual tool result.
        return tool_use_response(
            ("call_2", "search_policy", {"status": order["status"]})
        )

    def third(messages: list[dict[str, Any]]) -> SimpleNamespace:
        order = all_tool_results(messages)[0]
        policy = all_tool_results(messages)[1]
        guidance = policy["matches"][0]["guidance"] if policy.get("matches") else "No policy found."
        estimate = order.get("delivery_estimate") or "no estimate"
        return text_response(
            f"Order {order['order_id']} is {order['status']} "
            f"(delivery estimate: {estimate}). Guidance: {guidance}"
        )

    return ScriptedClient(first, second, third)


def missing_info_client() -> ScriptedClient:
    return ScriptedClient(
        lambda messages: text_response(
            "I can help with that, but I need an order number first. "
            "Could you share the order reference?"
        )
    )


def identifier_only_client() -> ScriptedClient:
    return ScriptedClient(
        lambda messages: text_response(
            "I have the reference A104. What would you like me to check about it?"
        )
    )


def compare_batch_client() -> ScriptedClient:
    """Request both order lookups in the same model response."""

    def first(messages: list[dict[str, Any]]) -> SimpleNamespace:
        return tool_use_response(
            ("call_1", "get_order_status", {"order_id": "A104"}),
            ("call_2", "get_order_status", {"order_id": "A205"}),
        )

    def second(messages: list[dict[str, Any]]) -> SimpleNamespace:
        results = all_tool_results(messages)[-2:]
        parts = [f"Order {r['order_id']} is {r['status']}." for r in results]
        return text_response(" ".join(parts))

    return ScriptedClient(first, second)


def compare_sequential_client() -> ScriptedClient:
    """Request the two order lookups across separate model iterations."""

    def first(messages: list[dict[str, Any]]) -> SimpleNamespace:
        return tool_use_response(("call_1", "get_order_status", {"order_id": "A104"}))

    def second(messages: list[dict[str, Any]]) -> SimpleNamespace:
        return tool_use_response(("call_2", "get_order_status", {"order_id": "A205"}))

    def third(messages: list[dict[str, Any]]) -> SimpleNamespace:
        results = all_tool_results(messages)[-2:]
        parts = [f"Order {r['order_id']} is {r['status']}." for r in results]
        return text_response(" ".join(parts))

    return ScriptedClient(first, second, third)


def not_found_client(order_id: str = "A999") -> ScriptedClient:
    def first(messages: list[dict[str, Any]]) -> SimpleNamespace:
        return tool_use_response(("call_1", "get_order_status", {"order_id": order_id}))

    def second(messages: list[dict[str, Any]]) -> SimpleNamespace:
        order = all_tool_results(messages)[0]
        if not order.get("found"):
            return text_response(
                f"I could not find order {order.get('order_id', order_id)}. "
                "No matching order exists, so I cannot confirm a shipping or "
                "delivery status."
            )
        return text_response(f"Order {order['order_id']} is {order['status']}.")

    return ScriptedClient(first, second)
