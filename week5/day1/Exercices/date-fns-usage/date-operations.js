const { addDays, format } = require("date-fns");

function displayDateInFiveDays() {
  const now = new Date();
  const result = addDays(now, 5);
  const formatted = format(result, "EEEE, dd MMMM yyyy HH:mm:ss");

  console.log(`Current date: ${format(now, "EEEE, dd MMMM yyyy HH:mm:ss")}`);
  console.log(`In 5 days: ${formatted}`);

  return formatted;
}

module.exports = displayDateInFiveDays;
