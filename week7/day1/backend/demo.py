"""Demo for Week 7 Day 1 exercises (runs without the browser).

It uses a temp DB and a fake orders API so it's fully reproducible.
"""

from __future__ import annotations

import os
import tempfile

import agent
import memory
import tools
from agent import run_agent_turn
from memory import ConversationNotFound, add_message, create_conversation, history_turns, init_db, load_conversation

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
            return {"query": {"q": "delivery delay late", "status": status}, "matches": [{"id": "delivery-delay-shipped", "guidance": "If a shipped order is late, check tracking first."}]}
        if status == "delivered":
            return {"query": {"q": "delivery delay late", "status": status}, "matches": []}
        return {"query": {"q": None, "status": status}, "matches": []}
    raise AssertionError(url)


tools._http_get_json = fake_get_json  # type: ignore[attr-defined]


def turn(owner, cid, text):
    history = history_turns(cid, owner)
    add_message(cid, owner, "user", text)
    r = run_agent_turn(message=text, history=history)
    add_message(cid, owner, "assistant", r["answer"], r["tool_calls"])
    print(f"USER: {text}")
    print(f"  tools: {[ (c['tool_name'], c['arguments']) for c in r['tool_calls'] ]}")
    print(f"  answer: {r['answer']}")
    print(f"  context: total={r['history_messages_total']} sent={r['history_messages_sent']} trimmed={r['history_messages_trimmed']}")
    print()
    return r


def main():
    td = tempfile.mkdtemp()
    try:
        memory.DB_PATH = os.path.join(td, "chat.db")
        init_db()
        owner = "demo-user"

        print("== Exercise 1 & 2: continue + follow-up ==")
        cid = create_conversation(owner)
        turn(owner, cid, "My order number is A104.")
        turn(owner, cid, "Check its current status.")
        turn(owner, cid, "What should I do if it arrives late?")

        print("== Exercise 3/4: reload / restart (same DB) ==")
        init_db()  # restart
        convo = load_conversation(cid, owner)
        print(f"restored conversation {convo['id']} with {len(convo['messages'])} stored messages")
        print()

        print("== Exercise 5: fresh conversation ==")
        cid2 = create_conversation(owner)
        turn(owner, cid2, "What is my order number?")

        print("== Exercise 6: ownership ==")
        try:
            load_conversation(cid, "owner-b")
        except ConversationNotFound:
            print("Access denied through the ownership query.")
        print()

        print("== Exercise 7: freshness ==")
        turn(owner, cid, "Check its current status again.")
        FAKE_ORDERS["A104"]["status"] = "delivered"
        print("(changed A104 status to delivered, simulating Express restart)")
        turn(owner, cid, "Check its current status again.")

        print("== Exercise 8: trimming (>4 completed turns) ==")
        cid3 = create_conversation(owner)
        for i in range(1, 7):
            add_message(cid3, owner, "user", f"msg-{i}")
            add_message(cid3, owner, "assistant", f"reply-{i}")
        r = turn(owner, cid3, "What is my order number?")
        print("stored: all 12 history messages; sent: last 8 (4 turns); trimmed: 4")
    finally:
        # Windows may keep the SQLite handle briefly; ignore cleanup failure.
        try:
            import shutil
            shutil.rmtree(td, ignore_errors=True)
        except Exception:
            pass


if __name__ == "__main__":
    main()
