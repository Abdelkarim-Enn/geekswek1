import { useState } from "react";
import FormComponent from "./FormComponent";
import "./App.css";

function App() {
  const [formData, setFormData] = useState({
    firstName: "",
    lastName: "",
    age: "",
    gender: "",
    destination: "",
    lactoseFree: false,
  });

  const handleChange = (event) => {
    const { name, value, type, checked } = event.target;

    setFormData((prevFormData) => ({
      ...prevFormData,
      [name]: type === "checkbox" ? checked : value,
    }));
  };

  const handleSubmit = (event) => {
    event.preventDefault();

    const params = new URLSearchParams();

    Object.entries(formData).forEach(([key, value]) => {
      if (key === "lactoseFree") {
        if (value) params.append(key, "on");
      } else if (value) {
        params.append(key, value);
      }
    });

    window.location.search = params.toString();
  };

  return (
    <FormComponent
      formData={formData}
      handleChange={handleChange}
      handleSubmit={handleSubmit}
    />
  );
}

export default App;
