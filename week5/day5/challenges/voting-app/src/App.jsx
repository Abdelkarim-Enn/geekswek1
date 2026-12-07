import { useState } from "react";
import "./App.css";

function App() {
  const [languages, setLanguages] = useState([
    { name: "Php", votes: 0 },
    { name: "Python", votes: 0 },
    { name: "JavaScript", votes: 0 },
    { name: "Java", votes: 0 },
  ]);

  const addVote = (name) => {
    setLanguages((prevLanguages) =>
      prevLanguages.map((language) =>
        language.name === name
          ? { ...language, votes: language.votes + 1 }
          : language
      )
    );
  };

  return (
    <div className="voting-app">
      <h1>Vote for your favorite language</h1>
      <ul>
        {languages.map((language) => (
          <li key={language.name}>
            <button onClick={() => addVote(language.name)}>
              {language.name}
            </button>
            <span className="votes">{language.votes} votes</span>
          </li>
        ))}
      </ul>
    </div>
  );
}

export default App;
