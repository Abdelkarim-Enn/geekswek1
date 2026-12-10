import os
from unittest.mock import Mock

import agent
import memory
import tools
from agent import run_agent_turn
from memory import (
    ConversationNotFound,
    add_message,
    create_conversation,
    history_turns,
    init_db,
    load_conversation,
)

FAKE_ORDERS = {
    "A104": {"order_id": "A104", "status": "shipped", "delivery_estimate": "2026-06-15"},
}


def fake_get_json(url: str):
    if "/orders/" in url:
        order_id = url.rsplit("/", 1)[-1]
        order = FAKE_ORDERS.get(order_id)
        if order is None:
            raise tools.ToolHTTPError(f"Order {order_id} was not found.", 404)
        return dict(order)
    if "/policies/search" in url:
        from urllib.parse import parse_qs, urlparse

        status = (parse_qs(urlparse(url).query).get("status") or [""])[0].lower()
        if status == "shipped":
            return {
                "query": {"q": "delivery delay late", "status": status},
                "matches": [{"id": "delivery-delay-shipped", "guidance": "If a shipped order is late, check tracking first."}],
            }
        if status == "delivered":
            return {"query": {"q": "delivery delay late", "status": status}, "matches": []}
        return {"query": {"q": None, "status": status}, "matches": []}
    raise AssertionError(url)


def setup_function():
    tools._http_get_json = fake_get_json  # type: ignore[attr-defined]
    FAKE_ORDERS["A104"] = {"order_id": "A104", "status": "shipped", "delivery_estimate": "2026-06-15"}


def use_temp_db(tmp_path, monkeypatch):
    db = tmp_path / "chat.db"
    monkeypatch.setattr(memory, "DB_PATH", str(db))
    init_db()
    return db


# Exercise 1
def test_follow_up_uses_remembered_order_and_tool(tmp_path, monkeypatch):
    use_temp_db(tmp_path, monkeypatch)
    owner = "owner-a"
    cid = create_conversation(owner)

    add_message(cid, owner, "user", "My order number is A104.")
    r1 = run_agent_turn(message="My order number is A104.", history=history_turns(cid, owner)[:-1])
    add_message(cid, owner, "assistant", r1["answer"], r1["tool_calls"])
    assert "A104" in r1["answer"]

    add_message(cid, owner, "user", "Check its current status.")
    r2 = run_agent_turn(message="Check its current status.", history=history_turns(cid, owner)[:-1])
    assert r2["tool_calls"]
    assert r2["tool_calls"][0]["tool_name"] == "get_order_status"
    assert r2["tool_calls"][0]["arguments"]["order_id"] == "A104"
    assert "shipped" in r2["answer"].lower()


# Exercise 2
def test_follow_up_policy_uses_retained_context(tmp_path, monkeypatch):
    use_temp_db(tmp_path, monkeypatch)
    owner = "owner-a"
    cid = create_conversation(owner)
    history = [
        {"role": "user", "content": "My order number is A104."},
        {"role": "assistant", "content": "Thanks. I have order A104. What would you like to know about it?"},
        {"role": "user", "content": "Check its current status."},
        {"role": "assistant", "content": "Order A104 is currently shipped. Estimated delivery: 2026-06-15."},
    ]
    for m in history:
        add_message(cid, owner, m["role"], m["content"])
    r = run_agent_turn(message="What should I do if it arrives late?", history=history)
    names = [c["tool_name"] for c in r["tool_calls"]]
    assert "get_order_status" in names
    assert "search_policy" in names
    assert "guidance" in r["answer"].lower() or "tracking" in r["answer"].lower()


# Exercise 3 + 4 (persistence across "reload"/restart = same DB file)
def test_history_persists_across_reload_and_restart(tmp_path, monkeypatch):
    use_temp_db(tmp_path, monkeypatch)
    owner = "owner-a"
    cid = create_conversation(owner)
    add_message(cid, owner, "user", "My order number is A104.")
    add_message(cid, owner, "assistant", "Thanks. I have order A104. What would you like to know about it?")

    # Simulate restart: re-init DB (same file) and load.
    init_db()
    convo = load_conversation(cid, owner)
    assert convo["id"] == cid
    assert len(convo["messages"]) == 2
    assert convo["messages"][0]["content"] == "My order number is A104."


# Exercise 5
def test_fresh_conversation_has_no_old_memory(tmp_path, monkeypatch):
    use_temp_db(tmp_path, monkeypatch)
    owner = "owner-a"
    cid1 = create_conversation(owner)
    add_message(cid1, owner, "user", "My order number is A104.")
    add_message(cid1, owner, "assistant", "Thanks. I have order A104. What would you like to know about it?")

    cid2 = create_conversation(owner)
    r = run_agent_turn(message="What is my order number?", history=history_turns(cid2, owner))
    assert r["tool_calls"] == []
    assert "don't know" in r["answer"].lower()
    assert "A104" not in r["answer"]


# Exercise 6
def test_ownership_enforced(tmp_path, monkeypatch):
    use_temp_db(tmp_path, monkeypatch)
    conversation_id = create_conversation("owner-a")
    try:
        load_conversation(conversation_id, "owner-b")
        raised = False
    except ConversationNotFound:
        raised = True
    assert raised


# Exercise 7
def test_freshness_rechecks_tool_after_status_change(tmp_path, monkeypatch):
    use_temp_db(tmp_path, monkeypatch)
    owner = "owner-a"
    history = [
        {"role": "user", "content": "My order number is A104."},
        {"role": "assistant", "content": "Thanks. I have order A104. What would you like to know about it?"},
        {"role": "user", "content": "Check its current status."},
        {"role": "assistant", "content": "Order A104 is currently shipped. Estimated delivery: 2026-06-15."},
    ]
    r1 = run_agent_turn(message="Check its current status again.", history=history)
    assert "shipped" in r1["answer"].lower()

    # Change synthetic status in "Express" (fake), simulating restart/change.
    FAKE_ORDERS["A104"]["status"] = "delivered"
    r2 = run_agent_turn(message="Check its current status again.", history=history)
    assert r2["tool_calls"][0]["tool_name"] == "get_order_status"
    assert "delivered" in r2["answer"].lower()
    assert "shipped" not in r2["answer"].lower()


# Exercise 8
def test_context_trimming_keeps_last_four_turns(tmp_path, monkeypatch):
    use_temp_db(tmp_path, monkeypatch)
    owner = "owner-a"
    cid = create_conversation(owner)
    # 6 completed turns = 12 messages
    for i in range(1, 7):
        add_message(cid, owner, "user", f"msg-{i}")
        add_message(cid, owner, "assistant", f"reply-{i}")

    all_history = history_turns(cid, owner)
    assert len(all_history) == 12  # stored

    r = run_agent_turn(message="What is my order number?", history=all_history, context_turns=4)
    assert r["history_messages_total"] == 12
    assert r["history_messages_sent"] == 8
    assert r["history_messages_trimmed"] == 4
    # The sent context is the last 4 turns (msg-3..msg-6/reply-3..reply-6)
    retained = all_history[-8:]
    assert retained[0]["content"] == "msg-3"
    assert retained[-1]["content"] == "reply-6"
