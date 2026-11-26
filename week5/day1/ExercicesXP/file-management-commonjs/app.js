const { readFile, writeFile } = require("./fileManager");

const helloPath = "Hello World.txt";
const byePath = "Bye World.txt";

console.log(`Reading ${helloPath}: ${readFile(helloPath).trim()}`);

writeFile(byePath, "Writing to the file");

console.log(`Reading ${byePath}: ${readFile(byePath)}`);
