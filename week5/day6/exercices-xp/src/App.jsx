import "./App.css";
import ErrorBoundary from "./ErrorBoundary";
import BuggyCounter from "./BuggyCounter";
import Lifecycle from "./Lifecycle";
import LifecycleUnmount from "./LifecycleUnmount";

function App() {
  return (
    <div className="app">
      <section>
        <h2>Exercise 1: React Error Boundary Simulation</h2>

        <h3>Simulation 1: two counters inside one ErrorBoundary</h3>
        <ErrorBoundary>
          <BuggyCounter />
          <BuggyCounter />
        </ErrorBoundary>

        <h3>Simulation 2: each counter in its own ErrorBoundary</h3>
        <ErrorBoundary>
          <BuggyCounter />
        </ErrorBoundary>
        <ErrorBoundary>
          <BuggyCounter />
        </ErrorBoundary>

        <h3>Simulation 3: counter without ErrorBoundary</h3>
        <p>Click 5 times to crash the whole app.</p>
        <BuggyCounter />
      </section>

      <section>
        <h2>Exercise 2: Lifecycle</h2>
        <Lifecycle />
      </section>

      <section>
        <h2>Exercise 3: Lifecycle #2 (unmounting)</h2>
        <LifecycleUnmount />
      </section>
    </div>
  );
}

export default App;
