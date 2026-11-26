const readline = require("readline");
const { addUser } = require("./users");

async function promptForUser() {
  const rl = readline.createInterface({
    input: process.stdin,
    output: process.stdout,
  });
  const answers = rl[Symbol.asyncIterator]();

  async function ask(question) {
    process.stdout.write(question);
    const next = await answers.next();
    return next.done ? "" : next.value;
  }

  const name = await ask("Name: ");
  const street = await ask("Street: ");
  const country = await ask("Country: ");
  rl.close();

  return addUser(name, street, country);
}

module.exports = promptForUser;
