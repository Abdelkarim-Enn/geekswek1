const axios = require("axios");
const chalk = require("chalk");

const weatherCodes = {
  0: "Clear sky",
  1: "Mainly clear",
  2: "Partly cloudy",
  3: "Overcast",
  45: "Fog",
  48: "Depositing rime fog",
  51: "Light drizzle",
  61: "Light rain",
  71: "Light snow",
  80: "Rain showers",
  95: "Thunderstorm",
};

async function getWeather(city) {
  try {
    const locationResponse = await axios.get(
      "https://geocoding-api.open-meteo.com/v1/search",
      { params: { name: city, count: 1, language: "en", format: "json" } }
    );

    const location = locationResponse.data.results && locationResponse.data.results[0];

    if (!location) {
      console.log(chalk.red(`No location found for "${city}".`));
      return null;
    }

    const weatherResponse = await axios.get(
      "https://api.open-meteo.com/v1/forecast",
      {
        params: {
          latitude: location.latitude,
          longitude: location.longitude,
          current: "temperature_2m,weather_code",
        },
      }
    );

    const current = weatherResponse.data.current;
    const description = weatherCodes[current.weather_code] || "Unknown weather";

    console.log(
      chalk.bold.cyan(`Weather in ${location.name}, ${location.country}:`)
    );
    console.log(chalk.yellow(`Temperature: ${current.temperature_2m}°C`));
    console.log(chalk.green(`Condition: ${description}`));

    return current;
  } catch (error) {
    console.error(chalk.red(`Could not fetch weather: ${error.message}`));
    return null;
  }
}

module.exports = getWeather;
