const fs = require("fs");
const path = require("path");

const source = path.join(__dirname, "source.txt");
const destination = path.join(__dirname, "destination.txt");

const content = fs.readFileSync(source, "utf8");
fs.writeFileSync(destination, content, "utf8");

console.log(`Copied ${source} to ${destination}`);
console.log(`Content: ${content.trim()}`);
