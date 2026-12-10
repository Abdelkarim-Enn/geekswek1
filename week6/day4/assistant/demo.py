"""Run the Week 6 Day 4 exercises against the Express orders API.

Start the API first:

    cd orders_api && npm install && npm start

Then, in another terminal:

    cd assistant && python demo.py
"""

from __future__ import annotations

import json
from urllib import request as urlrequest

from tools import ORDERS_API_URL, answer, execute_tool


def show_call(tool_call) -> None:
    if tool_call is None:
        print("  tool ran     : None")
        return
    if isinstance(tool_call, dict):
        data = tool_call
    else:
        data = tool_call.to_dict()
    print(f"  tool name    : {data['tool_name']}")
    print(f"  arguments    : {data['arguments']}")
    print(f"  handler      : {data['handler']}")
    print(f"  HTTP         : {data['http_method']} {data['http_url']}")
    print(f"  http made?   : {data['http_performed']}")
    print(f"  result       : {data['result']}")
    print(f"  error        : {data['error']}")
    print(f"  used in answer: {data['used_in_answer']}")


def patch_order(order_id: str, **changes) -> dict:
    payload = json.dumps(changes).encode("utf-8")
    request = urlrequest.Request(
        f"{ORDERS_API_URL}/orders/{order_id}",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="PATCH",
    )
    with urlrequest.urlopen(request, timeout=5) as response:
        return json.loads(response.read().decode("utf-8"))


def exercise_1() -> None:
    print("Exercise 1 - Inspect an invocation: 'Check order A104.'")
    response = answer("Check order A104.")
    show_call(response["tool_call"])
    print(f"  final answer : {response['answer']}")
    print()


def exercise_2() -> None:
    print("Exercise 2 - Test missing information: 'Where is my order?'")
    response = answer("Where is my order?")
    show_call(response["tool_call"])
    print(f"  final answer : {response['answer']}")
    print("  No order reference was invented.")
    print()


def exercise_3() -> None:
    print("Exercise 3 - Test validation directly")
    bad_args = execute_tool(
        name="get_order_status",
        arguments={"order_id": 104},
        user_message="Where is A104?",
    )
    print("  integer order_id:")
    show_call(bad_args)
    print()

    unknown = execute_tool(
        name="unknown_operation",
        arguments={},
        user_message="Hello",
    )
    print("  unknown tool:")
    show_call(unknown)
    print("  Neither call made an HTTP request.")
    print()


def exercise_4() -> None:
    print("Exercise 4 - Add a synthetic order: 'Where is order A407?'")
    response = answer("Where is order A407?")
    show_call(response["tool_call"])
    print(f"  final answer : {response['answer']}")
    print()


def exercise_5() -> None:
    print("Exercise 5 - Change a result")
    before = answer("Check order A104.")
    print("  before:")
    print(f"    result : {before['tool_call']['result']}")
    print(f"    answer : {before['answer']}")

    updated = patch_order(
        "A104", status="delivered", delivery_estimate="2026-06-10"
    )
    print(f"  PATCH /orders/A104 -> {updated}")

    after = answer("Check order A104.")
    print("  after:")
    print(f"    result : {after['tool_call']['result']}")
    print(f"    answer : {after['answer']}")
    print("  The answer adds no facts beyond the tool result.")
    print()

    # Restore the seed value so the demo can run again.
    patch_order("A104", status="shipped", delivery_estimate="2026-06-15")


if __name__ == "__main__":
    exercise_1()
    exercise_2()
    exercise_3()
    exercise_4()
    exercise_5()
