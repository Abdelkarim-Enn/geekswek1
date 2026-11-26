const chalk = require("chalk");

function greet(name = "Ninja") {
  console.log(chalk.bold.green(`Hello, ${name}! Welcome to the Ninja Utility.`));
}

module.exports = greet;
