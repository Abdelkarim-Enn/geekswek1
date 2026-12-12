import { useState } from "react";
import quotes from "./quotes";

function randomColor() {
  const hue = Math.floor(Math.random() * 360);
  const sat = 55 + Math.floor(Math.random() * 25);
  const light = 35 + Math.floor(Math.random() * 15);
  return `hsl(${hue}, ${sat}%, ${light}%)`;
}

function pickDifferentIndex(current, length) {
  if (length <= 1) return 0;
  let next = current;
  while (next === current) {
    next = Math.floor(Math.random() * length);
  }
  return next;
}

export default function App() {
  const [index, setIndex] = useState(() => Math.floor(Math.random() * quotes.length));
  const [accent, setAccent] = useState(() => randomColor());
  const [bg, setBg] = useState(() => randomColor());

  const current = quotes[index];

  const handleNewQuote = () => {
    setIndex((prev) => pickDifferentIndex(prev, quotes.length));
    const nextAccent = randomColor();
    setAccent(nextAccent);
    setBg(randomColor());
  };

  return (
    <div className="page" style={{ backgroundColor: bg }}>
      <div className="card" style={{ color: accent }}>
        <h1 className="quote">
          <span className="mark">"</span>
          {current.quote}
        </h1>
        <p className="author">- {current.author ? current.author : "Unknown"} -</p>
        <div className="actions">
          <button className="btn" style={{ backgroundColor: accent }} onClick={handleNewQuote}>
            New quote
          </button>
        </div>
      </div>
    </div>
  );
}
