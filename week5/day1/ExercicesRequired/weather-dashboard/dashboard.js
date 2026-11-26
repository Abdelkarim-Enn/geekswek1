const readline = require("readline");
const chalk = require("chalk");
const getWeather = require("./weather");

function startDashboard() {
  const rl = readline.createInterface({
    input: process.stdin,
    output: process.stdout,
  });

  console.log(chalk.bold.magenta("Weather Dashboard"));

  rl.question("Enter a city name: ", async (city) => {
    rl.close();
    await getWeather(city.trim());
  });
}

module.exports = startDashboard;
