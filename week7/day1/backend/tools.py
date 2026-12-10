"""Tools and execution for Week 6 Day 5 (agent loop).

The model proposes tool calls; ``execute_tool`` validates and runs them.
Handlers are the only code that touches HTTP.
"""

from __future__ import annotations

import json
import os
import re
from dataclasses import asdict, dataclass
from typing import Any, Callable, Optional
from urllib import error as urlerror
from urllib import parse as urlparse
from urllib import request as urlrequest

from pydantic import BaseModel, ConfigDict, Field, ValidationError

ORDERS_API_URL = os.environ.get("ORDERS_API_URL", "http://127.0.0.1:3005")

# ---------------------------------------------------------------------------
# Tool schemas (what the model sees)
# ---------------------------------------------------------------------------
TOOL_SCHEMAS: dict[str, dict[str, Any]] = {
    "get_order_status": {
        "name": "get_order_status",
        "description": (
            "Look up the current status and delivery estimate of an order. "
            "Use only when an order id is known."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "order_id": {
                    "type": "string",
                    "description": "Order id like A104.",
                }
            },
            "required": ["order_id"],
            "additionalProperties": False,
        },
    },
    "search_policy": {
        "name": "search_policy",
        "description": (
            "Search delivery/support policy guidance. Use after you know the "
            "order status so you can pass a relevant status and/or query."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "q": {"type": "string", "description": "Free-text query."},
                "status": {
                    "type": "string",
                    "description": "Order status to match, e.g. processing.",
                },
            },
            "additionalProperties": False,
        },
    },
}


# ---------------------------------------------------------------------------
# Validation
# ---------------------------------------------------------------------------
class GetOrderStatusArgs(BaseModel):
    model_config = ConfigDict(extra="forbid")
    order_id: str = Field(min_length=1, strict=True)


class SearchPolicyArgs(BaseModel):
    model_config = ConfigDict(extra="forbid")
    q: Optional[str] = Field(default=None, strict=True)
    status: Optional[str] = Field(default=None, strict=True)


ARGUMENT_MODELS: dict[str, type[BaseModel]] = {
    "get_order_status": GetOrderStatusArgs,
    "search_policy": SearchPolicyArgs,
}


class ToolHTTPError(RuntimeError):
    def __init__(self, message: str, status: Optional[int] = None) -> None:
        super().__init__(message)
        self.status = status


@dataclass
class ToolCall:
    tool_name: str
    arguments: dict[str, Any]
    tool_use_id: Optional[str] = None
    handler: Optional[str] = None
    http_method: Optional[str] = None
    http_url: Optional[str] = None
    http_status: Optional[int] = None
    result: Optional[dict[str, Any]] = None
    error: Optional[str] = None

    @property
    def http_performed(self) -> bool:
        return self.http_url is not None

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data["http_performed"] = self.http_performed
        return data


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
        raise ToolHTTPError(f"Cannot reach the orders API at {ORDERS_API_URL} ({error.reason}).")


def _handle_get_order_status(args: GetOrderStatusArgs):
    url = f"{ORDERS_API_URL}/orders/{args.order_id}"
    return {"method": "GET", "url": url}, _http_get_json(url)


def _handle_search_policy(args: SearchPolicyArgs):
    params = {}
    if args.q:
        params["q"] = args.q
    if args.status:
        params["status"] = args.status
    if not params:
        raise ToolHTTPError("search_policy requires q or status.")
    url = f"{ORDERS_API_URL}/policies/search?{urlparse.urlencode(params)}"
    return {"method": "GET", "url": url}, _http_get_json(url)


HANDLERS: dict[str, Callable[..., tuple[dict[str, str], dict[str, Any]]]] = {
    "get_order_status": _handle_get_order_status,
    "search_policy": _handle_search_policy,
}


def execute_tool(
    name: str,
    arguments: dict[str, Any],
    tool_use_id: Optional[str] = None,
) -> ToolCall:
    call = ToolCall(tool_name=name, arguments=arguments, tool_use_id=tool_use_id)

    model = ARGUMENT_MODELS.get(name)
    handler = HANDLERS.get(name)
    if model is None or handler is None:
        call.error = f"Unknown tool {name!r}. No handler is registered, so no HTTP request was made."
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
        call.error = f"Invalid arguments for tool {name!r}: {details}. The handler was not called, so no HTTP request was made."
        return call

    call.handler = handler.__name__
    try:
        request_info, result = handler(parsed)
    except ToolHTTPError as error:
        call.http_status = error.status
        call.error = str(error)
        return call

    call.http_method = request_info["method"]
    call.http_url = request_info["url"]
    call.http_status = 200
    call.result = result
    return call


ORDER_ID_PATTERN = re.compile(r"\b([A-Za-z]\d{2,})\b")


def extract_order_ids(text: str) -> list[str]:
    seen: set[str] = set()
    ids: list[str] = []
    for match in ORDER_ID_PATTERN.finditer(text):
        value = match.group(1).upper()
        if value not in seen:
            seen.add(value)
            ids.append(value)
    return ids
