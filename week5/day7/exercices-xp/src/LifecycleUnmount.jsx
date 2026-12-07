import React from "react";

class Child extends React.Component {
  componentWillUnmount() {
    alert("Unmounted");
  }

  render() {
    return <h3>Hello World!</h3>;
  }
}

class LifecycleUnmount extends React.Component {
  constructor(props) {
    super(props);
    this.state = { show: true };
  }

  deleteChild = () => {
    this.setState({ show: false });
  };

  render() {
    return (
      <div>
        {this.state.show && <Child />}
        <button onClick={this.deleteChild}>Delete</button>
      </div>
    );
  }
}

export default LifecycleUnmount;
