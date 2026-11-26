const pad = (value) => String(value).padStart(2, "0");

function formatTimeLeft(target, now = new Date()) {
  const difference = Math.max(0, target.getTime() - now.getTime());
  const days = Math.floor(difference / 86400000);
  const hours = Math.floor((difference % 86400000) / 3600000);
  const minutes = Math.floor((difference % 3600000) / 60000);
  const seconds = Math.floor((difference % 60000) / 1000);

  return `${days} days and ${pad(hours)}:${pad(minutes)}:${pad(seconds)} hours`;
}

function timeUntilJanuaryFirst() {
  const now = new Date();
  let target = new Date(now.getFullYear(), 0, 1);

  if (target <= now) {
    target = new Date(now.getFullYear() + 1, 0, 1);
  }

  return `The 1st January is in ${formatTimeLeft(target, now)}`;
}

function minutesLived(birthdate = "1998-06-15") {
  return Math.floor((Date.now() - new Date(birthdate).getTime()) / 60000);
}

function nextHoliday() {
  const now = new Date();
  const holidays = [
    { name: "New Year's Day", month: 0, day: 1 },
    { name: "Independence Day", month: 6, day: 4 },
    { name: "Christmas Day", month: 11, day: 25 },
  ];

  const upcoming = holidays
    .flatMap((holiday) => [
      new Date(now.getFullYear(), holiday.month, holiday.day),
      new Date(now.getFullYear() + 1, holiday.month, holiday.day),
    ])
    .map((date, index) => ({
      date,
      name: holidays[Math.floor(index / 2)].name,
    }))
    .filter((holiday) => holiday.date > now)
    .sort((a, b) => a.date - b.date)[0];

  return `Today is ${now.toDateString()}. The next holiday is ${
    upcoming.name
  }, in ${formatTimeLeft(upcoming.date, now)}`;
}

module.exports = { timeUntilJanuaryFirst, minutesLived, nextHoliday };
