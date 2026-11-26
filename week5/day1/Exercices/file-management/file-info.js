const path = require("path");
const fs = require("fs");

const filePath = path.join(__dirname, "data", "example.txt");

function displayFileInfo() {
  const exists = fs.existsSync(filePath);

  console.log(`File: ${filePath}`);
  console.log(`Exists: ${exists}`);

  if (!exists) {
    return null;
  }

  const stats = fs.statSync(filePath);

  console.log(`Size: ${stats.size} bytes`);
  console.log(`Creation time: ${stats.birthtime.toISOString()}`);

  return stats;
}

module.exports = displayFileInfo;
