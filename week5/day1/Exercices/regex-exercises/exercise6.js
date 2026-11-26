const readline = require("readline");

function isValidFullName(fullName) {
  return /^[A-Z][a-z]+ [A-Z][a-z]+$/.test(fullName);
}

if (require.main === module) {
  const rl = readline.createInterface({
    input: process.stdin,
    output: process.stdout,
  });

  rl.question("Enter your full name: ", (answer) => {
    console.log(
      isValidFullName(answer)
        ? "Valid full name."
        : "Invalid full name. Use two capitalized names separated by one space."
    );
    rl.close();
  });
}

module.exports = isValidFullName;
