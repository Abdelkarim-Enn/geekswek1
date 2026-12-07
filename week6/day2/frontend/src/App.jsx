import { useState } from "react";
import "./App.css";

const API_URL = "http://127.0.0.1:5001/chat";

function App() {
  const [message, setMessage] = useState("");
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [promptKind, setPromptKind] = useState("after");

  const sendMessage = async (event) => {
    event.preventDefault();

    const trimmed = message.trim();
    if (!trimmed || loading) return;

    setError("");
    setLoading(true);
    setMessages((prev) => [...prev, { role: "user", text: trimmed }]);
    setMessage("");

    try {
      const response = await fetch(API_URL, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message: trimmed, prompt: promptKind }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.error || "The server returned an error.");
      }

      setMessages((prev) => [...prev, { role: "assistant", text: data.reply }]);
    } catch (err) {
      setError(
        err.message === "Failed to fetch"
          ? "Cannot reach the server. Is Flask running on port 5001?"
          : err.message
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="chat-app">
      <header>
        <h1>Customer Support Chat</h1>
        <label className="prompt-switch">
          System prompt:
          <select
            value={promptKind}
            onChange={(event) => setPromptKind(event.target.value)}
          >
            <option value="before">before (week instructions)</option>
            <option value="after">after (improved rules)</option>
          </select>
        </label>
      </header>

      <main className="messages">
        {messages.length === 0 && (
          <p className="empty">Send a message to start the conversation.</p>
        )}

        {messages.map((item, index) => (
          <div key={index} className={`bubble ${item.role}`}>
            <span className="role">{item.role}</span>
            <p>{item.text}</p>
          </div>
        ))}

        {loading && <p className="loading">Assistant is typing…</p>}
        {error && <p className="error">{error}</p>}
      </main>

      <form onSubmit={sendMessage} className="composer">
        <input
          type="text"
          value={message}
          placeholder="Type your message…"
          onChange={(event) => setMessage(event.target.value)}
          disabled={loading}
        />
        <button type="submit" disabled={loading || !message.trim()}>
          {loading ? "Sending…" : "Send"}
        </button>
      </form>
    </div>
  );
}

export default App;
