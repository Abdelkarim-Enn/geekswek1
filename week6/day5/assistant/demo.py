"""Run the Week 6 Day 5 agent-loop exercises.

Start the API first:

    cd orders_api && npm install && npm start      # port 3005

Then, in another terminal:

    cd assistant && python demo.py
"""

from __future__ import annotations

from types import SimpleNamespace
from unittest.mock import Mock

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


def summary(label: str, result: dict) -> None:
    names = [event["name"] for event in result["trace"] if event["type"] == "tool_call"]
    print(f"  {label}")
    print(f"    status      : {result['status']} ({result['stop_reason']})")
    print(f"    model calls : {result['model_calls']}")
    print(f"    tool calls  : {result['tool_calls']}")
    print(f"    tools used  : {names}")
    print(f"    answer      : {result['answer']}")
    print()


def exercise_1() -> None:
    print("Exercise 1 - Follow a dependent sequence")
    result = run_agent(
        client=order_then_policy_client("A205"),
        model="scripted",
        message="Check order A205, then find the policy relevant to its current status.",
    )
    order = result["tool_results"][0]
    policy = result["tool_results"][1]
    print(f"  order lookup ran      : {order['name']} input={order['input']}")
    print(f"  order status           : {order['result'].get('status')}")
    print(f"  policy search input    : {policy['input']}")
    print(f"  policy status matched  : {policy['result']['matches'][0]['statuses']}")
    summary("result", result)


def exercise_2() -> None:
    print("Exercise 2 - Compare different requests")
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
    summary("'Where is order A104?'", where)
    summary("'Check order A104 and explain...'", explain)
    print("  Counts differ in this scripted run; a real model may batch or")
    print("  iterate differently, so do not hard-code these numbers.")
    print()


def exercise_3() -> None:
    print("Exercise 3 - Test missing information")
    result = run_agent(
        client=missing_info_client(),
        model="scripted",
        message="Check my order and explain what I should do next.",
    )
    summary("missing reference", result)

    later = run_agent(
        client=identifier_only_client(),
        model="scripted",
        message="A104",
    )
    summary("later message 'A104' (no earlier request)", later)


def exercise_4() -> None:
    print("Exercise 4 - Test independent calls")
    batch = run_agent(
        client=compare_batch_client(),
        model="scripted",
        message="Compare the statuses of orders A104 and A205.",
    )
    batch_iterations = [
        event["iteration"] for event in batch["trace"] if event["type"] == "tool_call"
    ]
    summary("batched in one response", batch)
    print(f"  tool-call iterations   : {batch_iterations}")
    print()

    sequential = run_agent(
        client=compare_sequential_client(),
        model="scripted",
        message="Compare the statuses of orders A104 and A205.",
    )
    seq_iterations = [
        event["iteration"]
        for event in sequential["trace"]
        if event["type"] == "tool_call"
    ]
    summary("across separate iterations", sequential)
    print(f"  tool-call iterations   : {seq_iterations}")
    print()


def exercise_5() -> None:
    print("Exercise 5 - Verify a model-call limit without a live model")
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

    print(f"  status      : {result['status']}")
    print(f"  stop_reason : {result['stop_reason']}")
    print(f"  tool_calls  : {result['tool_calls']}")
    print("  No tool executed: no model-call budget remained to interpret it.")
    print()


def exercise_6() -> None:
    print("Exercise 6 - Inspect a nonexistent order")
    result = run_agent(
        client=not_found_client("A999"),
        model="scripted",
        message="Check order A999 and explain its delivery status.",
    )
    lookup = result["tool_results"][0]
    print(f"  lookup result : {lookup['result']}")
    summary("final", result)
    print("  'not found' is reported as-is, not as canceled or delivered.")
    print()


if __name__ == "__main__":
    exercise_1()
    exercise_2()
    exercise_3()
    exercise_4()
    exercise_5()
    exercise_6()
