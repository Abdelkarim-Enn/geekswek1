import { useState } from "react";

export default function App() {
  const [num1, setNum1] = useState("");
  const [num2, setNum2] = useState("");
  const [operation, setOperation] = useState("add");
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");

  const calculate = () => {
    const a = parseFloat(num1);
    const b = parseFloat(num2);

    if (Number.isNaN(a) || Number.isNaN(b)) {
      setError("Please enter two valid numbers.");
      setResult(null);
      return;
    }

    let value;
    switch (operation) {
      case "add":
        value = a + b;
        break;
      case "subtract":
        value = a - b;
        break;
      case "multiply":
        value = a * b;
        break;
      case "divide":
        if (b === 0) {
          setError("Cannot divide by zero.");
          setResult(null);
          return;
        }
        value = a / b;
        break;
      default:
        value = a + b;
    }

    setError("");
    setResult(Number.isInteger(value) ? value : parseFloat(value.toFixed(10)));
  };

  const symbol = {
    add: "+",
    subtract: "-",
    multiply: "×",
    divide: "÷",
  }[operation];

  return (
    <div className="page">
      <div className="card">
        <p className="eyebrow">Week 7 · Day 2</p>
        <h1 className="title">React Calculator</h1>
        <p className="subtitle">Enter two numbers and choose an operation.</p>

        <div className="fields">
          <label className="field">
            <span>First number</span>
            <input
              type="number"
              value={num1}
              onChange={(e) => setNum1(e.target.value)}
              placeholder="e.g. 12"
            />
          </label>

          <div className="op-select">
            <label className="field">
              <span>Operation</span>
              <select value={operation} onChange={(e) => setOperation(e.target.value)}>
                <option value="add">Addition (+)</option>
                <option value="subtract">Subtraction (-)</option>
                <option value="multiply">Multiplication (×)</option>
                <option value="divide">Division (÷)</option>
              </select>
            </label>
          </div>

          <label className="field">
            <span>Second number</span>
            <input
              type="number"
              value={num2}
              onChange={(e) => setNum2(e.target.value)}
              placeholder="e.g. 8"
            />
          </label>
        </div>

        <button className="btn" onClick={calculate}>
          Add Them
        </button>

        {error && <p className="error">{error}</p>}

        {result !== null && !error && (
          <div className="result" aria-live="polite">
            <span className="result-label">
              {num1} {symbol} {num2} =
            </span>
            <span className="result-value">{result}</span>
          </div>
        )}
      </div>
    </div>
  );
}
