const products = require("./products");

function findProductByName(name) {
  return products.find((product) => product.name === name);
}

["Laptop", "Coffee Mug", "Headphones", "Unknown"].forEach((name) => {
  const product = findProductByName(name);

  if (product) {
    console.log(
      `${product.name} | Price: $${product.price} | Category: ${product.category}`
    );
  } else {
    console.log(`No product found with the name "${name}".`);
  }
});

module.exports = findProductByName;
