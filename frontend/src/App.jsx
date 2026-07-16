import { useState } from "react";
import { addName, listNames } from "./api";

export default function App() {
  const [name, setName] = useState("");
  const [names, setNames] = useState([]);
  const [status, setStatus] = useState("");
  const [error, setError] = useState("");

  // Send the entered name to the backend, which stores it in the database.
  async function handleAdd(e) {
    e.preventDefault();
    setError("");
    setStatus("");
    if (!name.trim()) {
      setError("Please enter a name.");
      return;
    }
    try {
      await addName(name.trim());
      setStatus(`Saved "${name.trim()}"`);
      setName("");
    } catch (err) {
      setError(err.message);
    }
  }

  // Ask the backend for all names (backend reads them from the database).
  async function handleList() {
    setError("");
    setStatus("");
    try {
      const data = await listNames();
      setNames(data.items || []);
      setStatus(`Loaded ${data.count} name(s).`);
    } catch (err) {
      setError(err.message);
    }
  }

  return (
    <div className="container">
      <h1>Names App</h1>
      <p className="subtitle">frontend → backend → database</p>

      <form onSubmit={handleAdd} className="row">
        <input
          type="text"
          placeholder="Enter a name"
          value={name}
          onChange={(e) => setName(e.target.value)}
        />
        <button type="submit">Add</button>
      </form>

      <button className="list-btn" onClick={handleList}>
        List
      </button>

      {status && <p className="status ok">{status}</p>}
      {error && <p className="status err">{error}</p>}

      <ul className="names">
        {names.map((n) => (
          <li key={n.id}>{n.name}</li>
        ))}
      </ul>
    </div>
  );
}
