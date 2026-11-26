const axios = require("axios");

async function fetchAndDisplayPosts() {
  try {
    const response = await axios.get("https://jsonplaceholder.typicode.com/posts");

    console.log(`Posts fetched: ${response.data.length}`);
    response.data.forEach((post) => console.log(post.title));

    return response.data;
  } catch (error) {
    console.error(`Error fetching posts: ${error.message}`);
    return [];
  }
}

module.exports = fetchAndDisplayPosts;
