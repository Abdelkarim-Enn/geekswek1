import { people } from "./data.js";

function averageAge(persons) {
  if (persons.length === 0) {
    return 0;
  }

  return persons.reduce((total, person) => total + person.age, 0) / persons.length;
}

console.log(`People: ${people.map((person) => person.name).join(", ")}`);
console.log(`Average age: ${averageAge(people).toFixed(2)} years`);
