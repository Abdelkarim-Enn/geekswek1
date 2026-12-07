function FormComponent({ formData, handleChange, handleSubmit }) {
  return (
    <div className="form-container">
      <h1>React Form Container</h1>

      <form onSubmit={handleSubmit}>
        <label>
          First Name:
          <input
            type="text"
            name="firstName"
            value={formData.firstName}
            onChange={handleChange}
          />
        </label>

        <label>
          Last Name:
          <input
            type="text"
            name="lastName"
            value={formData.lastName}
            onChange={handleChange}
          />
        </label>

        <label>
          Age:
          <input
            type="number"
            name="age"
            value={formData.age}
            onChange={handleChange}
          />
        </label>

        <label>
          Gender:
          <select name="gender" value={formData.gender} onChange={handleChange}>
            <option value="">Select</option>
            <option value="male">Male</option>
            <option value="female">Female</option>
          </select>
        </label>

        <label>
          Destination:
          <select
            name="destination"
            value={formData.destination}
            onChange={handleChange}
          >
            <option value="">Select</option>
            <option value="Japan">Japan</option>
            <option value="France">France</option>
            <option value="Brazil">Brazil</option>
          </select>
        </label>

        <label className="checkbox">
          <input
            type="checkbox"
            name="lactoseFree"
            checked={formData.lactoseFree}
            onChange={handleChange}
          />
          Lactose free
        </label>

        <button type="submit">Submit</button>
      </form>

      <div className="preview">
        <h2>Your information</h2>
        <p>First Name: {formData.firstName}</p>
        <p>Last Name: {formData.lastName}</p>
        <p>Age: {formData.age}</p>
        <p>Gender: {formData.gender}</p>
        <p>Destination: {formData.destination}</p>
        <p>Lactose free: {formData.lactoseFree ? "Yes" : "No"}</p>
      </div>
    </div>
  );
}

export default FormComponent;
