"""Agent loop with conversation context for Week 7 Day 1.

- The full conversation is stored in SQLite (memory.py).
- Only the last N completed turns are sent as context to the planner.
- Tools are executed by the application; the model never calls Express directly.
"""

from __future__ import annotations

import json
import os
from typing import Any, Optional

from tools import TOOL_SCHEMAS, extract_order_ids, execute_tool

SYSTEM_PROMPT = (
    "You are a support assistant. Use tools for facts. "
    "Never invent an order id, status, delivery estimate, or policy. "
    "If the user asks about an order but gives no order id, ask for it. "
    "If a lookup fails, report that clearly and do not guess a status. "
    "Use the conversation history for context, but ALWAYS re-check the order "
    "status with the tool when the user asks for the current status. "
    "Ground your answer only in tool results."
)

DEFAULT_CONTEXT_TURNS = 4  # last 4 completed turns = 8 messages (user+assistant)


def _text_block(text: str) -> dict[str, Any]:
    return {"type": "text", "text": text}


def _tool_use_block(tool_use_id: str, name: str, arguments: dict[str, Any]) -> dict[str, Any]:
    return {"type": "tool_use", "id": tool_use_id, "name": name, "input": arguments}


class OfflinePlanner:
    """Deterministic stand-in for a model (no API key needed)."""

    def __init__(self) -> None:
        self.calls = 0

    def create(self, *, model, max_tokens, system, messages, tools):  # noqa: ARG002
        self.calls += 1
        last_user = _last_user_text(messages)
        tool_results = _collect_tool_results(messages)
        # Resolve order id from current message OR recent conversation context.
        order_ids = extract_order_ids(_conversation_text(messages))

        if tool_results:
            order_results = [r for r in tool_results if r["name"] == "get_order_status"]
            policy_results = [r for r in tool_results if r["name"] == "search_policy"]
            if order_results and not policy_results and _needs_policy(last_user):
                blocks = []
                for i, order_result in enumerate(order_results, start=1):
                    payload = order_result["result"] or {}
                    status = (payload.get("status") or "").lower()
                    if status:
                        blocks.append(
                            _tool_use_block(
                                f"offline-policy-{self.calls}-{i}",
                                "search_policy",
                                {"status": status, "q": "delivery delay late"},
                            )
                        )
                if blocks:
                    return _response("tool_use", blocks)
            return _response("end_turn", [_text_block(_compose_answer(last_user, tool_results, _conversation_text(messages)))])

        if not order_ids:
            # Asking for "my order number" with no context at all.
            if _asks_for_known_order_number(last_user, messages):
                return _response(
                    "end_turn",
                    [_text_block("I don't know your order number. Could you share it?")],
                )
            return _response(
                "end_turn",
                [_text_block("I can help with that, but I need the order number. Could you share it?")],
            )

        # For a status check / follow-up, look up the (possibly remembered) order.
        if _asks_for_status(last_user) or _needs_policy(last_user):
            blocks = [
                _tool_use_block(f"offline-order-{self.calls}-{i}", "get_order_status", {"order_id": oid})
                for i, oid in enumerate(order_ids[:1], start=1)  # one order for follow-ups
            ]
            return _response("tool_use", blocks)

        # User just gave the number (no explicit action) — acknowledge.
        return _response(
            "end_turn",
            [_text_block(f"Thanks. I have order {order_ids[0]}. What would you like to know about it?")],
        )


def _response(stop_reason: str, content: list[dict[str, Any]]):
    from types import SimpleNamespace

    normalized = []
    for block in content:
        normalized.append(SimpleNamespace(**block) if isinstance(block, dict) else block)
    return SimpleNamespace(stop_reason=stop_reason, content=normalized)


def _last_user_text(messages: list[dict[str, Any]]) -> str:
    for message in reversed(messages):
        if message.get("role") != "user":
            continue
        content = message.get("content")
        if isinstance(content, str):
            return content
        if isinstance(content, list):
            # Skip tool_result-only user messages; we want the human's text.
            texts = [b.get("text", "") for b in content if b.get("type") == "text"]
            joined = "\n".join(t for t in texts if t)
            if joined.strip():
                return joined
    return ""


def _conversation_text(messages: list[dict[str, Any]]) -> str:
    parts: list[str] = []
    for message in messages:
        content = message.get("content")
        if isinstance(content, str):
            parts.append(content)
        elif isinstance(content, list):
            for b in content:
                if b.get("type") == "text":
                    parts.append(b.get("text", ""))
    return "\n".join(parts)


def _collect_tool_results(messages: list[dict[str, Any]]) -> list[dict[str, Any]]:
    results: list[dict[str, Any]] = []
    tool_names: dict[str, str] = {}
    for message in messages:
        content = message.get("content")
        if not isinstance(content, list):
            continue
        for block in content:
            if block.get("type") == "tool_use":
                tool_names[block.get("id")] = block.get("name")
            if block.get("type") == "tool_result":
                payload = block.get("content")
                try:
                    parsed = json.loads(payload) if isinstance(payload, str) else payload
                except ValueError:
                    parsed = {"raw": payload}
                results.append(
                    {
                        "tool_use_id": block.get("tool_use_id"),
                        "name": tool_names.get(block.get("tool_use_id"), "unknown"),
                        "result": parsed.get("result") if isinstance(parsed, dict) else None,
                        "error": parsed.get("error") if isinstance(parsed, dict) else None,
                        "raw": parsed,
                    }
                )
    return results


def _needs_policy(user_text: str) -> bool:
    text = user_text.lower()
    return any(word in text for word in ("late", "policy", "guidance", "should i do", "what do i do", "arrive"))


def _asks_for_status(user_text: str) -> bool:
    text = user_text.lower()
    return any(word in text for word in ("status", "where is", "check", "track", "current"))


def _asks_for_known_order_number(user_text: str, messages: list[dict[str, Any]]) -> bool:
    text = user_text.lower()
    return "order number" in text and len([m for m in messages if m.get("role") == "user"]) <= 1


def _compose_answer(user_text: str, tool_results: list[dict[str, Any]], context_text: str) -> str:
    order_results = [r for r in tool_results if r["name"] == "get_order_status"]
    policy_results = [r for r in tool_results if r["name"] == "search_policy"]
    lines: list[str] = []
    for item in order_results:
        result = item.get("result")
        error = item.get("error")
        if error or not result:
            ids = extract_order_ids(context_text)
            oid = ids[-1] if ids else "that order"
            lines.append(f"I could not find a matching order for {oid}. {error or 'The lookup returned no result.'}")
            continue
        line = f"Order {result['order_id']} is currently {result['status']}."
        if result.get("delivery_estimate"):
            line += f" Estimated delivery: {result['delivery_estimate']}."
        else:
            line += " No delivery estimate is available yet."
        lines.append(line)

    if _needs_policy(user_text) and policy_results:
        guidance: list[str] = []
        for item in policy_results:
            result = item.get("result") or {}
            for match in (result.get("matches") or []):
                text = match.get("guidance")
                if text and text not in guidance:
                    guidance.append(text)
        if guidance:
            lines.append("Guidance: " + " ".join(guidance[:2]))
    return " ".join(lines) if lines else "I could not find the information needed to answer that."


def _normalize_block(block: Any) -> dict[str, Any]:
    if isinstance(block, dict):
        return block
    data = {"type": getattr(block, "type", None)}
    if data["type"] == "text":
        data["text"] = getattr(block, "text", "")
    elif data["type"] == "tool_use":
        data["id"] = getattr(block, "id", None)
        data["name"] = getattr(block, "name", None)
        data["input"] = getattr(block, "input", None)
    return data


def _extract_text(blocks: list[dict[str, Any]]) -> str:
    return "\n".join(b.get("text", "") for b in blocks if b.get("type") == "text").strip()


def run_agent_turn(
    *,
    message: str,
    history: Optional[list[dict[str, str]]] = None,
    context_turns: int = DEFAULT_CONTEXT_TURNS,
    client: Any = None,
    model: Optional[str] = None,
    max_model_calls: int = 4,
    max_tool_calls: int = 6,
) -> dict[str, Any]:
    planner = OfflinePlanner()
    history = history or []
    # Context trimming: keep only the last N completed turns (2 messages per turn).
    retained = history[-(context_turns * 2) :]
    trimmed_count = len(history) - len(retained)
    messages: list[dict[str, Any]] = [*retained, {"role": "user", "content": message}]

    tool_trace: list[dict[str, Any]] = []
    model_calls = 0
    stop_reason = "not_started"

    for _ in range(max_model_calls):
        model_calls += 1
        if client is None:
            response = planner.create(
                model=model,
                max_tokens=500,
                system=SYSTEM_PROMPT,
                messages=messages,
                tools=list(TOOL_SCHEMAS.values()),
            )
        else:
            response = client.messages.create(
                model=model or os.environ.get("ANTHROPIC_MODEL", "claude-sonnet-4-20250514"),
                max_tokens=500,
                system=SYSTEM_PROMPT,
                messages=messages,
                tools=list(TOOL_SCHEMAS.values()),
            )

        stop_reason = getattr(response, "stop_reason", None) or "unknown"
        content = [_normalize_block(block) for block in (getattr(response, "content", []) or [])]
        messages.append({"role": "assistant", "content": content})
        tool_uses = [b for b in content if b.get("type") == "tool_use"]

        if stop_reason != "tool_use" or not tool_uses:
            return {
                "answer": _extract_text(content),
                "tool_calls": tool_trace,
                "model_calls": model_calls,
                "stop_reason": stop_reason,
                "context_turns_configured": context_turns,
                "history_messages_total": len(history),
                "history_messages_sent": len(retained),
                "history_messages_trimmed": trimmed_count,
            }

        if model_calls >= max_model_calls:
            return {
                "answer": "Stopped before executing tools because the model-call limit was reached.",
                "tool_calls": tool_trace,
                "model_calls": model_calls,
                "stop_reason": "model_call_limit",
                "context_turns_configured": context_turns,
                "history_messages_total": len(history),
                "history_messages_sent": len(retained),
                "history_messages_trimmed": trimmed_count,
            }

        tool_results_for_model: list[dict[str, Any]] = []
        for tool_use in tool_uses:
            if len(tool_trace) >= max_tool_calls:
                break
            call = execute_tool(name=tool_use.get("name"), arguments=tool_use.get("input") or {}, tool_use_id=tool_use.get("id"))
            tool_trace.append(call.to_dict())
            payload = {"result": call.result, "error": call.error}
            if call.result and "order_id" in call.result:
                payload["order_id"] = call.result["order_id"]
            tool_results_for_model.append(
                {"type": "tool_result", "tool_use_id": tool_use.get("id"), "content": json.dumps(payload)}
            )

        messages.append({"role": "user", "content": tool_results_for_model})

    return {
        "answer": "Stopped because the model-call limit was reached.",
        "tool_calls": tool_trace,
        "model_calls": model_calls,
        "stop_reason": "model_call_limit",
        "context_turns_configured": context_turns,
        "history_messages_total": len(history),
        "history_messages_sent": len(retained),
        "history_messages_trimmed": trimmed_count,
    }
