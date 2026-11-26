const greet = require("./greeting");
const displayColorfulMessage = require("./colorful-message");
const displayFileContent = require("./read-file");

console.log("=== Daily Challenge ===");
console.log(greet("challenge user"));
displayColorfulMessage();
displayFileContent();
console.log("=== End of Challenge ===");
