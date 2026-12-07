import { useState } from "react";

function Events() {
  const [isToggleOn, setIsToggleOn] = useState(true);
  const [text, setText] = useState("");

  const clickMe = () => {
    alert("I was clicked");
  };

  const handleKeyDown = (event) => {
    if (event.key === "Enter") {
      alert(text);
    }
  };

  const toggle = () => {
    setIsToggleOn(!isToggleOn);
  };

  return (
    <div>
      <button onClick={clickMe}>Click Me</button>

      <div>
        <input
          type="text"
          value={text}
          placeholder="Type and press Enter"
          onChange={(event) => setText(event.target.value)}
          onKeyDown={handleKeyDown}
        />
      </div>

      <button onClick={toggle}>{isToggleOn ? "ON" : "OFF"}</button>
    </div>
  );
}

export default Events;
