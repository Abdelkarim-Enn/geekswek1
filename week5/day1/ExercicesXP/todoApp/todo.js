export default class TodoList {
  constructor() {
    this.tasks = [];
  }

  addTask(description) {
    const task = {
      id: this.tasks.length + 1,
      description,
      completed: false,
    };

    this.tasks.push(task);
    return task;
  }

  markComplete(id) {
    const task = this.tasks.find((task) => task.id === id);

    if (!task) {
      return false;
    }

    task.completed = true;
    return true;
  }

  listTasks() {
    return this.tasks;
  }
}
