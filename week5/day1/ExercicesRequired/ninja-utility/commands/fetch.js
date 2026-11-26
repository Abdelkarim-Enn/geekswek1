const axios = require("axios");
const chalk = require("chalk");

async function fetchData() {
  try {
    const response = await axios.get(
      "https://jsonplaceholder.typicode.com/users"
    );

    console.log(chalk.cyan(`Fetched ${response.data.length} users:`));
    response.data.forEach((user) => {
      console.log(
        chalk.white(`${user.id}. ${user.name} - ${user.email}`)
      );
    });

    return response.data;
  } catch (error) {
    console.error(chalk.red(`Fetch failed: ${error.message}`));
    return [];
  }
}

module.exports = fetchData;
