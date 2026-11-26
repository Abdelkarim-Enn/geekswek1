const chalk = require("chalk");

function displayColorfulMessage() {
  console.log(chalk.bold.green("This is a colorful message!"));
  console.log(chalk.cyan("Node.js modules are fun."));
}

module.exports = displayColorfulMessage;
