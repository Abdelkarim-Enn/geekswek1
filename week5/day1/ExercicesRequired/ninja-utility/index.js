const { program } = require("commander");
const greet = require("./commands/greet");
const fetchData = require("./commands/fetch");
const read = require("./commands/read");

program
  .name("ninja-utility")
  .description("A small command-line utility built with Node.js")
  .version("1.0.0");

program
  .command("greet")
  .description("Print a colorful greeting")
  .argument("[name]", "name to greet", "Ninja")
  .action((name) => greet(name));

program
  .command("fetch")
  .description("Fetch and display users from a public API")
  .action(() => fetchData());

program
  .command("read")
  .description("Read and display the content of a file")
  .argument("<file>", "path of the file to read")
  .action((file) => read(file));

program.parse(process.argv);
