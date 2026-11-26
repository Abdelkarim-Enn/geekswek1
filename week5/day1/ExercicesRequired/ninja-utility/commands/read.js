const fs = require("fs");
const chalk = require("chalk");

function read(filePath) {
  try {
    const content = fs.readFileSync(filePath, "utf8");

    console.log(chalk.cyan(`Content of ${filePath}:`));
    console.log(chalk.white(content.trim()));

    return content;
  } catch (error) {
    console.error(chalk.red(`Could not read ${filePath}: ${error.message}`));
    return null;
  }
}

module.exports = read;
