const list = document.querySelector("#assignments");
const error = document.querySelector("#error");

function showError(message) {
  error.hidden = false;
  error.textContent = message;
}

fetch("/api/groups")
  .then((response) => {
    if (!response.ok) {
      throw new Error("Could not load class data");
    }
    return response.json();
  })
  .then((data) => {
    const rows = [];
    for (const group of data.groups) {
      for (const name of group.members) {
        rows.push({ name, group: group.group });
      }
    }
    rows.sort((a, b) => a.group - b.group || a.name.localeCompare(b.name));
    if (rows.length === 0) {
      const item = document.createElement("li");
      item.textContent = "No students";
      list.append(item);
      return;
    }
    for (const row of rows) {
      const item = document.createElement("li");
      item.textContent = `${row.name}, group ${row.group}`;
      list.append(item);
    }
  })
  .catch((err) => {
    showError(err.message);
  });
