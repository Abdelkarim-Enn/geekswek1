const { faker } = require("@faker-js/faker");

const users = [];

function addUser(name, street, country) {
  const user = { name, street, country };
  users.push(user);
  return user;
}

function addFakeUser() {
  return addUser(
    faker.person.fullName(),
    faker.location.streetAddress(),
    faker.location.country()
  );
}

module.exports = { users, addUser, addFakeUser };
