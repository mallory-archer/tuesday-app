import { useEffect, useState } from "react";

export default function App() {
  const [rows, setRows] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    let cancelled = false;

    fetch("/api/groups")
      .then((response) => {
        if (!response.ok) {
          throw new Error("Could not load class data");
        }
        return response.json();
      })
      .then((data) => {
        if (cancelled) {
          return;
        }
        const next = [];
        for (const group of data.groups) {
          for (const name of group.members) {
            next.push({ name, group: group.group });
          }
        }
        next.sort((a, b) => a.group - b.group || a.name.localeCompare(b.name));
        setRows(next);
      })
      .catch((err) => {
        if (!cancelled) {
          setError(err.message);
        }
      });

    return () => {
      cancelled = true;
    };
  }, []);

  return (
    <>
      <h1>GROUPS</h1>
      <p id="error" hidden={!error}>
        {error}
      </p>
      <ul id="assignments">
        {rows?.length === 0 ? <li>No students</li> : null}
        {rows?.map((row, index) => (
          <li key={`${row.group}-${index}`}>
            {row.name}, <span className="group">GROUP {row.group}</span>
          </li>
        ))}
      </ul>
    </>
  );
}
