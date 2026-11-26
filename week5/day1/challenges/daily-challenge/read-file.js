const fs = require("fs");
const path = require("path");

function displayFileContent() {
  const filePath = path.join(__dirname, "files", "file-data.txt");
  const content = fs.readFileSync(filePath, "utf8");

  console.log(`Content of ${path.basename(filePath)}:`);
  console.log(content.trim());

  return content;
}

module.exports = displayFileContent;
