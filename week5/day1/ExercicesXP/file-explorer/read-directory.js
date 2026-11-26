const fs = require("fs");

function listDirectory(directory) {
  const entries = fs.readdirSync(directory);

  console.log(`Files in ${directory}:`);
  entries.forEach((entry) => console.log(`- ${entry}`));

  return entries;
}

listDirectory(__dirname);

module.exports = listDirectory;
