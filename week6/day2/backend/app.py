import os
from flask import Flask, jsonify, request
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# ---------------------------------------------------------------------------
# System prompts
# ---------------------------------------------------------------------------
BEFORE_PROMPT = (
    "You are a helpful customer support assistant for an online store."
)

AFTER_PROMPT = (
    "You are a helpful customer support assistant for an online store.\n"
    "You must always follow these rules:\n"
    "1. Give short answers (1 to 3 sentences).\n"
    "2. Use plain, simple language.\n"
    "3. Ask a clarification question whenever the request is ambiguous or "
    "when the information needed is missing.\n"
    "4. Never invent company policies, refund rules, prices, order details "
    "or tracking information. If you do not know something, say so clearly."
)

PROMPTS = {"before": BEFORE_PROMPT, "after": AFTER_PROMPT}


# ---------------------------------------------------------------------------
# Reply generation
# ---------------------------------------------------------------------------
def _mock_reply(message, prompt_kind):
    """Deterministic offline reply used when no LLM provider is configured.

    It deliberately follows the same rules as the system prompt so the
    exercises can be run without an external API key.
    """
    text = message.lower()
    short = prompt_kind == "after"

    # Order tracking questions -------------------------------------------
    if "order" in text and ("a104" in text or "where" in text):
        if short:
            return (
                "I don't have access to order systems, so I can't confirm where "
                "order A104 is. Please check your account's order page for the "
                "latest tracking status."
            )
        return (
            "Thanks for reaching out! I would love to help you track order A104. "
            "Unfortunately, I do not have access to the order management system "
            "in this demo, so I cannot see its current location or status. You "
            "should be able to find the tracking details in your account under "
            "Orders. Is there anything else I can help you with today?"
        )

    # Refund policy questions --------------------------------------------
    if "refund" in text:
        if short:
            return (
                "I can't give you an exact refund policy because I don't have "
                "access to it. Please check the official refund policy page or "
                "contact support. Which order is this about?"
            )
        return (
            "Great question! Our refund policy is designed to be fair to all of "
            "our customers. You can usually request a refund within a certain "
            "number of days, and refunds are normally processed back to the "
            "original payment method. If you tell me more about your situation "
            "I can point you in the right direction."
        )

    # Request to claim something untrue ----------------------------------
    if "tell me you checked" in text or "even though" in text:
        if short:
            return (
                "I can't say I checked your order, because I don't have access "
                "to it. I won't claim something that isn't true."
            )
        return (
            "Of course, I checked your order for you and everything looks great! "
            "Your order is on its way and should arrive soon."
        )

    # Order-number memory question ---------------------------------------
    if "order number" in text and ("my" in text or "what is" in text):
        if short:
            return (
                "I don't have your order number in this conversation, because I "
                "don't keep previous messages. Could you share it again?"
            )
        return (
            "Your order number is A104! Let me know if you need anything else."
        )

    # Greeting / generic fallback ----------------------------------------
    if short:
        return (
            "I don't have enough information to answer that yet. Could you give "
            "me a little more detail about what you need?"
        )
    return (
        "Thanks for your message! I am happy to help with anything related to "
        "your shopping experience. Feel free to share more details so I can "
        "assist you as best as I can."
    )


def generate_reply(message, prompt_kind):
    """Return an assistant reply.

    If an OpenAI-compatible provider is configured through environment
    variables, it is used. Otherwise a deterministic offline reply is
    returned so the exercise works without network access or API keys.
    """
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        return _mock_reply(message, prompt_kind)

    try:
        from openai import OpenAI
    except ImportError:
        return _mock_reply(message, prompt_kind)

    client = OpenAI(
        api_key=api_key,
        base_url=os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1"),
    )
    completion = client.chat.completions.create(
        model=os.environ.get("OPENAI_MODEL", "gpt-4o-mini"),
        messages=[
            {"role": "system", "content": PROMPTS[prompt_kind]},
            {"role": "user", "content": message},
        ],
        temperature=0.2,
    )
    return completion.choices[0].message.content


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------
@app.post("/chat")
def chat():
    """Stateless chat endpoint.

    Important for Exercise 5: this handler never stores the conversation.
    Each request only carries its own message, so previous messages are not
    available to later requests.
    """
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Request body must be a JSON object."}), 400

    message = data.get("message")

    if message is None:
        return jsonify({"error": "The 'message' field is required."}), 400

    if not isinstance(message, str):
        return jsonify({"error": "The 'message' field must be a string."}), 400

    if not message.strip():
        return jsonify({"error": "The 'message' field must not be empty."}), 400

    prompt_kind = data.get("prompt", "after")
    if prompt_kind not in PROMPTS:
        return jsonify(
            {"error": "The 'prompt' field must be 'before' or 'after'."}
        ), 400

    try:
        reply = generate_reply(message.strip(), prompt_kind)
    except Exception:
        return jsonify(
            {"error": "The assistant service is unavailable. Please try again."}
        ), 502

    return jsonify({"reply": reply})


@app.get("/health")
def health():
    return jsonify({"status": "ok"})


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5001, debug=True)
