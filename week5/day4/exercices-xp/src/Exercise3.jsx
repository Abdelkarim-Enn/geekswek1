import "./Exercise.css";

const styleHeader = {
  color: "white",
  backgroundColor: "DodgerBlue",
  padding: "10px",
  fontFamily: "Arial",
};

function Exercise() {
  return (
    <div className="exercise">
      <h1 style={styleHeader}>Styled Header</h1>

      <p className="para">
        This is a paragraph styled with a CSS class inside a React component.
      </p>

      <a href="https://react.dev" target="_blank" rel="noreferrer">
        Learn more about React
      </a>

      <form>
        <label htmlFor="name">Name:</label>
        <input id="name" type="text" placeholder="Your name" />
        <button type="submit">Submit</button>
      </form>

      <img
        src="https://upload.wikimedia.org/wikipedia/commons/a/a7/React-icon.svg"
        alt="React logo"
        width="120"
      />

      <ul>
        <li>JSX</li>
        <li>Components</li>
        <li>Props</li>
      </ul>
    </div>
  );
}

export default Exercise;
