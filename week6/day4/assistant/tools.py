"""Tool-calling layer for Week 6, Day 4.

The model never talks to Express directly. It only produces a tool name and
arguments. ``execute_tool`` validates both against the registry, then the
registered handler performs exactly one HTTP request and returns the API result.
The whole invocation is captured in a ``ToolCall`` trace so every exercise can
be inspected.

    execute_tool(name, arguments, user_message) -> ToolCall
"""

from __future__ import annotations

import json
import os
import re
from dataclasses import asdict, dataclass
from typing import Any, Callable, Optional
from urllib import error as urlerror
from urllib import request as urlrequest

from pydantic import BaseModel, ConfigDict, Field, ValidationError

ORDERS_API_URL = os.environ.get("ORDERS_API_URL", "http://127.0.0.1:3004")

# ---------------------------------------------------------------------------
# Tool schema (the contract the model sees)
# ---------------------------------------------------------------------------
GET_ORDER_STATUS_SCHEMA: dict[str, Any] = {
    "name": "get_order_status",
    "description": (
        "Look up the current status and delivery estimate of an order. "
        "Use it only when the customer provides an order id."
    ),
    "parameters": {
        "type": "object",
        "properties": {
            "order_id": {
                "type": "string",
                "description": "The order id, for example A104.",
            }
        },
        "required": ["order_id"],
        "additionalProperties": False,
    },
}

TOOL_SCHEMAS: dict[str, dict[str, Any]] = {
    GET_ORDER_STATUS_SCHEMA["name"]: GET_ORDER_STATUS_SCHEMA,
}


# ---------------------------------------------------------------------------
# Argument schemas (the validation the application enforces)
# ---------------------------------------------------------------------------
class GetOrderStatusArgs(BaseModel):
    model_config = ConfigDict(extra="forbid")

    # strict=True means an integer such as 104 is rejected instead of being
    # silently turned into "104".
    order_id: str = Field(min_length=1, strict=True)


ARGUMENT_MODELS: dict[str, type[BaseModel]] = {
    "get_order_status": GetOrderStatusArgs,
}


# ---------------------------------------------------------------------------
# Errors and trace
# ---------------------------------------------------------------------------
class ToolHTTPError(RuntimeError):
    def __init__(self, message: str, status: Optional[int] = None) -> None:
        super().__init__(message)
        self.status = status


@dataclass
class ToolCall:
    tool_name: str
    arguments: dict[str, Any]
    user_message: Optional[str] = None
    handler: Optional[str] = None
    http_method: Optional[str] = None
    http_url: Optional[str] = None
    result: Optional[dict[str, Any]] = None
    error: Optional[str] = None
    used_in_answer: bool = False

    @property
    def http_performed(self) -> bool:
        return self.http_url is not None

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data["http_performed"] = self.http_performed
        return data


# ---------------------------------------------------------------------------
# HTTP transport (kept separate so tests can replace it)
# ---------------------------------------------------------------------------
def _http_get_json(url: str) -> dict[str, Any]:
    try:
        with urlrequest.urlopen(url, timeout=5) as response:
            return json.loads(response.read().decode("utf-8"))
    except urlerror.HTTPError as error:
        detail = error.read().decode("utf-8", errors="replace")
        try:
            message = json.loads(detail).get("error", detail)
        except (ValueError, AttributeError):
            message = detail
        raise ToolHTTPError(message or "The orders API returned an error.", error.code)
    except urlerror.URLError as error:
        raise ToolHTTPError(
            f"Cannot reach the orders API at {ORDERS_API_URL} ({error.reason})."
        )


# ---------------------------------------------------------------------------
# Handler
# ---------------------------------------------------------------------------
def _handle_get_order_status(args: GetOrderStatusArgs) -> tuple[dict[str, str], dict[str, Any]]:
    url = f"{ORDERS_API_URL}/orders/{args.order_id}"
    data = _http_get_json(url)
    return {"method": "GET", "url": url}, data


HANDLERS: dict[str, Callable[..., tuple[dict[str, str], dict[str, Any]]]] = {
    "get_order_status": _handle_get_order_status,
}


# ---------------------------------------------------------------------------
# Dispatcher
# ---------------------------------------------------------------------------
def execute_tool(
    name: str,
    arguments: dict[str, Any],
    user_message: Optional[str] = None,
) -> ToolCall:
    """Validate and run a tool call. Invalid input never reaches HTTP."""
    call = ToolCall(
        tool_name=name,
        arguments=arguments,
        user_message=user_message,
    )

    model = ARGUMENT_MODELS.get(name)
    handler = HANDLERS.get(name)

    if model is None or handler is None:
        call.error = (
            f"Unknown tool {name!r}. No handler is registered, so no HTTP "
            "request was made."
        )
        return call

    if not isinstance(arguments, dict):
        call.error = "Tool arguments must be a JSON object."
        return call

    try:
        parsed = model.model_validate(arguments)
    except ValidationError as error:
        details = "; ".join(
            f"{'.'.join(str(part) for part in item['loc'])}: {item['msg']}"
            for item in error.errors()
        )
        call.error = (
            f"Invalid arguments for tool {name!r}: {details}. "
            "The handler was not called, so no HTTP request was made."
        )
        return call

    call.handler = handler.__name__

    try:
        request_info, result = handler(parsed)
    except ToolHTTPError as error:
        call.http_method = "GET"
        call.http_url = f"{ORDERS_API_URL}/orders/{parsed.order_id}"
        call.error = str(error)
        return call

    call.http_method = request_info["method"]
    call.http_url = request_info["url"]
    call.result = result
    return call


# ---------------------------------------------------------------------------
# Final answer (grounded only in the tool result)
# ---------------------------------------------------------------------------
ORDER_ID_PATTERN = re.compile(r"\b([A-Za-z]\d{2,})\b")


def answer(user_message: str) -> dict[str, Any]:
    """Run the assistant turn: optionally call a tool, then answer.

    The final text only uses fields returned by the API. If no order id is
    present, no tool runs and no order reference is invented.
    """
    match = ORDER_ID_PATTERN.search(user_message)

    if not match:
        return {
            "answer": (
                "I can look up the order for you, but I need the order number. "
                "Could you share it?"
            ),
            "tool_call": None,
        }

    order_id = match.group(1).upper()
    call = execute_tool(
        "get_order_status",
        {"order_id": order_id},
        user_message=user_message,
    )

    if call.error or call.result is None:
        return {
            "answer": f"I could not look up order {order_id}. {call.error}",
            "tool_call": call.to_dict(),
        }

    result = call.result
    text = f"Order {result['order_id']} is {result['status']}."
    if result.get("delivery_estimate"):
        text += f" Estimated delivery: {result['delivery_estimate']}."
    else:
        text += " No delivery estimate is available yet."

    call.used_in_answer = True
    return {"answer": text, "tool_call": call.to_dict()}
