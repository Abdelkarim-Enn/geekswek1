import TodoList from "./todo.js";

const todoList = new TodoList();

todoList.addTask("Learn Node.js modules");
todoList.addTask("Practice file operations");
todoList.addTask("Build a weather dashboard");
todoList.markComplete(1);
todoList.markComplete(3);

console.log("Todo list:");
todoList.listTasks().forEach((task) => {
  console.log(
    `${task.id}. [${task.completed ? "x" : " "}] ${task.description}`
  );
});
