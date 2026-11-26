const { users, addFakeUser } = require("./users");
const promptForUser = require("./prompt-user");

for (let i = 0; i < 5; i += 1) {
  addFakeUser();
}

async function main() {
  console.log("Generated users:");
  console.log(JSON.stringify(users, null, 2));

  await promptForUser();

  console.log("Users after prompt:");
  console.log(JSON.stringify(users, null, 2));
}

main();
