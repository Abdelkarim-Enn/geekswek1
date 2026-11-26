function returnNumbers(text) {
  const digits = text.match(/\d/g);
  return digits ? digits.join("") : "";
}

if (require.main === module) {
  console.log(returnNumbers("k5k3q2g5z6x9bn"));
}

module.exports = returnNumbers;
