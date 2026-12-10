import { useEffect, useState } from "react";

const API = "http://127.0.0.1:5003";
const STORAGE_KEY = "week7day1_conversation_id";
const USER_KEY = "week7day1_user_id";

export default function App() {
  const [userId, setUserId] = useState(localStorage.getItem(USER_KEY) || "demo-user");
  const [conversationId, setConversationId] = useState(localStorage.getItem(STORAGE_KEY) || "");
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [contextInfo, setContextInfo] = useState(null);

  useEffect(() => {
    localStorage.setItem(USER_KEY, userId);
  }, [userId]);

  useEffect(() => {
    if (!conversationId) return;
    localStorage.setItem(STORAGE_KEY, conversationId);
    loadConversation(conversationId, userId);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [conversationId]);

  async function loadConversation(id, owner) {
    setError("");
    try {
      const res = await fetch(`${API}/conversations/${id}`, { headers: { "X-User-Id": owner } });
      const data = await res.json();
      if (!res.ok) throw new Error(data.error || "Failed to load conversation.");
      setMessages(data.messages || []);
    } catch (e) {
      setError(e.message);
      setMessages([]);
    }
  }

  async function send(e) {
    e.preventDefault();
    const text = input.trim();
    if (!text || loading) return;
    setError("");
    setLoading(true);
    setMessages((m) => [...m, { role: "user", content: text }]);
    setInput("");
    try {
      const res = await fetch(`${API}/chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json", "X-User-Id": userId },
        body: JSON.stringify({ message: text, conversation_id: conversationId || null }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.error || "Request failed.");
      if (data.conversation_id !== conversationId) setConversationId(data.conversation_id);
      setMessages((m) => [...m, { role: "assistant", content: data.reply, tool_trace: data.tool_calls }]);
      setContextInfo(data.context);
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  }

  function newConversation() {
    localStorage.removeItem(STORAGE_KEY);
    setConversationId("");
    setMessages([]);
    setContextInfo(null);
    setError("");
  }

  return (
    <div className="app">
      <header>
        <h1>Week 7 · Day 1 — Conversation Memory</h1>
        <p>Flask + SQLite memory, tool-backed agent, React chat.</p>
      </header>

      <div className="meta">
        <label>
          X-User-Id
          <input value={userId} onChange={(e) => setUserId(e.target.value)} />
        </label>
        <div className="meta-row">
          <span>conversation_id: <code>{conversationId || "(new)"}</code></span>
          <button type="button" className="secondary" onClick={newConversation}>New conversation</button>
          <button type="button" className="secondary" onClick={() => conversationId && loadConversation(conversation_id, userId)}>Reload</button>
        </div>
        {contextInfo && (
          <div className="context">
            context: {contextInfo.history_messages_sent}/{contextInfo.history_messages_total} msgs sent (trimmed {contextInfo.history_messages_trimmed}), last {contextInfo.turns_configured} turns
          </div>
        )}
      </div>

      <main className="chat">
        {messages.length === 0 && <div className="empty">Start a conversation. The server stores history in SQLite.</div>}
        {messages.map((m, i) => (
          <div key={i} className={`msg ${m.role}`}>
            <div className="role">{m.role}</div>
            <div className="content">{m.content}</div>
            {m.tool_trace && m.tool_trace.length > 0 && (
              <details className="trace">
                <summary>tool trace ({m.tool_trace.length})</summary>
                <pre>{JSON.stringify(m.tool_trace, null, 2)}</pre>
              </details>
            )}
          </div>
        ))}
        {loading && <div className="msg assistant"><div className="role">assistant</div><div className="content muted">Thinking…</div></div>}
      </main>

      {error && <div className="error">{error}</div>}

      <form className="composer" onSubmit={send}>
        <input value={input} onChange={(e) => setInput(e.target.value)} placeholder="Type a message…" />
        <button type="submit" disabled={loading}>Send</button>
      </form>
    </div>
  );
}
