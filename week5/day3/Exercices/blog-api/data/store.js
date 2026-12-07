// In-memory blog post store shared by the post routes.
const posts = [];
let nextId = 1;

function list() {
  return posts;
}

function findById(id) {
  return posts.find((post) => post.id === id) || null;
}

function create({ title, content }) {
  const post = {
    id: nextId,
    title,
    content,
    timestamp: new Date().toISOString(),
  };

  nextId += 1;
  posts.push(post);

  return post;
}

function update(post, { title, content }) {
  if (title !== undefined) {
    post.title = title;
  }

  if (content !== undefined) {
    post.content = content;
  }

  post.timestamp = new Date().toISOString();

  return post;
}

function remove(post) {
  const index = posts.indexOf(post);
  posts.splice(index, 1);

  return post;
}

module.exports = { list, findById, create, update, remove };
