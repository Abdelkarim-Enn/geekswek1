const returnNumbers = require("./exercise5");
const isValidFullName = require("./exercise6");

console.log(`Numbers found: ${returnNumbers("k5k3q2g5z6x9bn")}`);

["John Doe", "john Doe", "John  Doe", "John Doe3"].forEach((name) => {
  console.log(`${name}: ${isValidFullName(name)}`);
});
