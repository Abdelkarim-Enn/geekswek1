const _ = require("lodash");
const { add, multiply } = require("./math");

const sum = add(12, 8);
const product = multiply(6, 7);
const numbers = _.range(1, 6).map((value) => multiply(value, sum));

console.log(`Addition: 12 + 8 = ${sum}`);
console.log(`Multiplication: 6 * 7 = ${product}`);
console.log(`Numbers: ${numbers.join(", ")}`);
console.log(`Total with lodash: ${_.sum(numbers)}`);
