import os
from flask import Flask, jsonify, request
from flask_cors import CORS

from agent import DEFAULT_CONTEXT_TURNS, run_agent_turn
from memory import (
    ConversationNotFound,
    add_message,
    create_conversation,
    history_turns,
    init_db,
    load_conversation,
)

app = Flask(__name__)
CORS(app)
init_db()


def _owner_id() -> str:
    # Demonstration identity: trusted header in this local exercise.
    # In production this would come from real authentication.
    return request.headers.get("X-User-Id", "demo-user")


@app.post("/chat")
def chat():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Request body must be a JSON object."}), 400

    message = data.get("message")
    if not isinstance(message, str) or not message.strip():
        return jsonify({"error": "The 'message' field must be a non-empty string."}), 400

    owner_id = _owner_id()
    conversation_id = data.get("conversation_id")
    context_turns = data.get("context_turns", DEFAULT_CONTEXT_TURNS)
    if not isinstance(context_turns, int) or context_turns < 1:
        context_turns = DEFAULT_CONTEXT_TURNS

    try:
        if conversation_id:
            history = history_turns(conversation_id, owner_id)
        else:
            conversation_id = create_conversation(owner_id)
            history = []
    except ConversationNotFound:
        return jsonify({"error": "Conversation not found."}), 404

    # Store the user message before running the agent.
    add_message(conversation_id, owner_id, "user", message.strip())
    result = run_agent_turn(
        message=message.strip(),
        history=history,
        context_turns=context_turns,
    )
    add_message(conversation_id, owner_id, "assistant", result["answer"], result["tool_calls"])

    return jsonify(
        {
            "conversation_id": conversation_id,
            "reply": result["answer"],
            "tool_calls": result["tool_calls"],
            "context": {
                "turns_configured": result["context_turns_configured"],
                "history_messages_total": result["history_messages_total"],
                "history_messages_sent": result["history_messages_sent"],
                "history_messages_trimmed": result["history_messages_trimmed"],
            },
        }
    )


@app.get("/conversations/<conversation_id>")
def get_conversation(conversation_id: str):
    try:
        convo = load_conversation(conversation_id, _owner_id())
    except ConversationNotFound:
        return jsonify({"error": "Conversation not found."}), 404
    return jsonify(convo)


@app.get("/health")
def health():
    return jsonify({"status": "ok"})


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5003, debug=True)
