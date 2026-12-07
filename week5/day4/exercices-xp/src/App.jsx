import "./App.css";
import UserFavoriteAnimals from "./UserFavoriteAnimals";
import Exercise from "./Exercise3";

const user = {
  firstName: "Bob",
  lastName: "Dylan",
  favAnimals: ["Horse", "Turtle", "Elephant", "Monkey"],
};

const myElement = <h1>I Love JSX!</h1>;
const sum = 5 + 5;

function App() {
  return (
    <div className="app">
      <section>
        <h2>Exercise 1: Working with JSX</h2>
        <p>Hello World!</p>
        {myElement}
        <p>React is {sum} times better with JSX</p>
      </section>

      <section>
        <h2>Exercise 2: Objects and Props</h2>
        <h3>{user.firstName}</h3>
        <h3>{user.lastName}</h3>
        <UserFavoriteAnimals favAnimals={user.favAnimals} />
      </section>

      <section>
        <h2>Exercise 3: HTML Tags in React</h2>
        <Exercise />
      </section>
    </div>
  );
}

export default App;
