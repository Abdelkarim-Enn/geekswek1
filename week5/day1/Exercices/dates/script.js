const { timeUntilJanuaryFirst, minutesLived, nextHoliday } = require("./date");

console.log(timeUntilJanuaryFirst());
console.log(`You have lived ${minutesLived()} minutes.`);
console.log(nextHoliday());
