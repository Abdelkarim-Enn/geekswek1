"""Conversation storage for Week 7 Day 1.

SQLite is the source of truth. Ownership is enforced in the query (never by
returning a row and checking later).
"""

from __future__ import annotations

import json
import os
import sqlite3
import uuid
from datetime import datetime, timezone
from typing import Any

DB_PATH = os.environ.get("CHAT_DB_PATH", os.path.join(os.path.dirname(__file__), "chat.db"))


class ConversationNotFound(LookupError):
    """Raised when a conversation does not exist for the given owner."""


def _connect() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def init_db() -> None:
    with _connect() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS conversations (
                id TEXT PRIMARY KEY,
                owner_id TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                conversation_id TEXT NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                tool_trace_json TEXT,
                created_at TEXT NOT NULL,
                FOREIGN KEY(conversation_id) REFERENCES conversations(id)
            )
            """
        )
        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_messages_conv ON messages(conversation_id, id)"
        )


def create_conversation(owner_id: str) -> str:
    conversation_id = str(uuid.uuid4())
    with _connect() as conn:
        conn.execute(
            "INSERT INTO conversations (id, owner_id, created_at) VALUES (?, ?, ?)",
            (conversation_id, owner_id, _now()),
        )
    return conversation_id


def load_conversation(conversation_id: str, owner_id: str) -> dict[str, Any]:
    """Load a conversation only when it belongs to owner_id."""
    with _connect() as conn:
        row = conn.execute(
            "SELECT id, owner_id, created_at FROM conversations WHERE id = ? AND owner_id = ?",
            (conversation_id, owner_id),
        ).fetchone()
        if row is None:
            raise ConversationNotFound("Conversation not found.")

        messages = conn.execute(
            """
            SELECT role, content, tool_trace_json, created_at
            FROM messages
            WHERE conversation_id = ?
            ORDER BY id ASC
            """,
            (conversation_id,),
        ).fetchall()

    return {
        "id": row["id"],
        "owner_id": row["owner_id"],
        "created_at": row["created_at"],
        "messages": [
            {
                "role": m["role"],
                "content": m["content"],
                "tool_trace": json.loads(m["tool_trace_json"]) if m["tool_trace_json"] else None,
                "created_at": m["created_at"],
            }
            for m in messages
        ],
    }


def add_message(
    conversation_id: str,
    owner_id: str,
    role: str,
    content: str,
    tool_trace: list[dict[str, Any]] | None = None,
) -> None:
    # Ownership check is part of the write: only insert when the conversation
    # belongs to this owner.
    with _connect() as conn:
        owned = conn.execute(
            "SELECT 1 FROM conversations WHERE id = ? AND owner_id = ?",
            (conversation_id, owner_id),
        ).fetchone()
        if owned is None:
            raise ConversationNotFound("Conversation not found.")
        conn.execute(
            """
            INSERT INTO messages (conversation_id, role, content, tool_trace_json, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                conversation_id,
                role,
                content,
                json.dumps(tool_trace) if tool_trace is not None else None,
                _now(),
            ),
        )


def history_turns(conversation_id: str, owner_id: str) -> list[dict[str, str]]:
    """Return stored turns as [{role, content}] for the agent context."""
    convo = load_conversation(conversation_id, owner_id)
    return [{"role": m["role"], "content": m["content"]} for m in convo["messages"]]
