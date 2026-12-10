"""Agent loop for Week 6, Day 5.

The loop depends only on an Anthropic-style ``client.messages.create`` return
value (``stop_reason`` plus ``content`` blocks). It never imports a real model,
so the control flow can be verified with a ``Mock`` or a scripted client.

Tools come from ``tools.py``:
- ``get_order_status(order_id)``  -> Express ``GET /orders/:orderId``
- ``search_policy(q?, status?)``  -> Express ``GET /policies/search``

``run_agent`` owns the model-call budget. If the budget runs out on the very
response that requests a tool, the tool is not executed, because no model call
is left to interpret its result.
"""

from __future__ import annotations

import json
from typing import Any, Optional

from tools import ORDERS_API_URL, TOOL_SCHEMAS, execute_tool

MAX_TOKENS = 1024
DEFAULT_MAX_MODEL_CALLS = 6

ANTHROPIC_TOOLS: list[dict[str, Any]] = list(TOOL_SCHEMAS.values())

SYSTEM_PROMPT = (
    "You are a customer support agent for an online store. "
    "Use the tools to look up real data instead of guessing. "
    "Never invent an order id, a status, a delivery estimate or a policy. "
    "When a lookup does not find an order, say so; do not reinterpret "
    "'not found' as cancelled or delivered."
)


# ---------------------------------------------------------------------------
# Tool runner
# ---------------------------------------------------------------------------
def run_tool(name: str, arguments: dict[str, Any], tool_use_id: Optional[str] = None) -> dict[str, Any]:
    """Execute one tool through the validated dispatcher in ``tools.py``."""
    call = execute_tool(name, arguments, tool_use_id=tool_use_id)

    if call.error:
        if call.http_status == 404 and name == "get_order_status":
            return {
                "found": False,
                "order_id": arguments.get("order_id") if isinstance(arguments, dict) else None,
                "message": "No matching order was found.",
            }
        return {"found": False, "error": call.error}

    if name == "get_order_status":
        return {"found": True, **call.result}

    if name == "search_policy":
        matches = call.result.get("matches", [])
        return {"found": bool(matches), **call.result}

    return call.result


# ---------------------------------------------------------------------------
# Normalisation helpers
# ---------------------------------------------------------------------------
def _block_to_dict(block: Any) -> dict[str, Any]:
    if isinstance(block, dict):
        return block
    block_type = getattr(block, "type", None)
    result: dict[str, Any] = {"type": block_type}
    if block_type == "tool_use":
        result["id"] = getattr(block, "id", None)
        result["name"] = getattr(block, "name", None)
        result["input"] = getattr(block, "input", {}) or {}
    elif block_type == "text":
        result["text"] = getattr(block, "text", "")
    return result


def _result(
    status: str,
    stop_reason: Optional[str],
    *,
    answer: str,
    model_calls: int,
    tool_calls: int,
    tool_results: list[dict[str, Any]],
    trace: list[dict[str, Any]],
    messages: list[dict[str, Any]],
    note: Optional[str] = None,
) -> dict[str, Any]:
    data: dict[str, Any] = {
        "status": status,
        "stop_reason": stop_reason,
        "answer": answer,
        "model_calls": model_calls,
        "tool_calls": tool_calls,
        "tool_results": tool_results,
        "trace": trace,
        "messages": messages,
    }
    if note:
        data["note"] = note
    return data


# ---------------------------------------------------------------------------
# Agent loop
# ---------------------------------------------------------------------------
def run_agent(
    client: Any,
    model: str,
    message: str,
    max_model_calls: int = DEFAULT_MAX_MODEL_CALLS,
    system: str = SYSTEM_PROMPT,
    tools: Optional[list[dict[str, Any]]] = None,
) -> dict[str, Any]:
    """Run one agent turn and return a trace plus the final answer."""
    messages: list[dict[str, Any]] = [{"role": "user", "content": message}]
    trace: list[dict[str, Any]] = []
    tool_results: list[dict[str, Any]] = []
    model_calls = 0
    tool_calls = 0

    if max_model_calls < 1:
        return _result(
            "stopped",
            "model_call_limit",
            answer="",
            model_calls=model_calls,
            tool_calls=tool_calls,
            tool_results=tool_results,
            trace=trace,
            messages=messages,
            note="No model calls are allowed.",
        )

    while True:
        if model_calls >= max_model_calls:
            return _result(
                "stopped",
                "model_call_limit",
                answer="",
                model_calls=model_calls,
                tool_calls=tool_calls,
                tool_results=tool_results,
                trace=trace,
                messages=messages,
                note="Model-call budget exhausted before a final answer.",
            )

        try:
            response = client.messages.create(
                model=model,
                max_tokens=MAX_TOKENS,
                system=system,
                tools=tools if tools is not None else ANTHROPIC_TOOLS,
                messages=messages,
            )
        except Exception as error:  # noqa: BLE001 - surface any client failure
            return _result(
                "error",
                "client_error",
                answer="",
                model_calls=model_calls,
                tool_calls=tool_calls,
                tool_results=tool_results,
                trace=trace,
                messages=messages,
                note=f"{type(error).__name__}: {error}",
            )

        model_calls += 1
        stop_reason = getattr(response, "stop_reason", None)
        content = [
            _block_to_dict(block)
            for block in (getattr(response, "content", []) or [])
        ]
        requested = [
            block["name"] for block in content if block.get("type") == "tool_use"
        ]
        trace.append(
            {
                "type": "model_call",
                "call": model_calls,
                "stop_reason": stop_reason,
                "tool_requests": requested,
            }
        )

        if stop_reason != "tool_use":
            answer = "".join(
                block.get("text", "")
                for block in content
                if block.get("type") == "text"
            ).strip()
            return _result(
                "completed",
                stop_reason,
                answer=answer,
                model_calls=model_calls,
                tool_calls=tool_calls,
                tool_results=tool_results,
                trace=trace,
                messages=messages,
            )

        # Tools were requested, but there is no model call left to read their
        # results. Do not execute them.
        if model_calls >= max_model_calls:
            return _result(
                "stopped",
                "model_call_limit",
                answer="",
                model_calls=model_calls,
                tool_calls=tool_calls,
                tool_results=tool_results,
                trace=trace,
                messages=messages,
                note=(
                    "Stopped before executing tools: no model-call budget "
                    "remained to interpret their results."
                ),
            )

        messages.append({"role": "assistant", "content": content})

        result_blocks: list[dict[str, Any]] = []
        for block in content:
            if block.get("type") != "tool_use":
                continue

            name = block.get("name")
            arguments = block.get("input") or {}
            tool_calls += 1
            result = run_tool(name, arguments, tool_use_id=block.get("id"))

            tool_results.append(
                {
                    "id": block.get("id"),
                    "name": name,
                    "input": arguments,
                    "result": result,
                }
            )
            trace.append(
                {
                    "type": "tool_call",
                    "iteration": model_calls,
                    "id": block.get("id"),
                    "name": name,
                    "input": arguments,
                    "result": result,
                }
            )
            result_blocks.append(
                {
                    "type": "tool_result",
                    "tool_use_id": block.get("id"),
                    "content": json.dumps(result),
                }
            )

        messages.append({"role": "user", "content": result_blocks})


__all__ = ["run_agent", "run_tool", "ANTHROPIC_TOOLS", "ORDERS_API_URL", "SYSTEM_PROMPT"]
