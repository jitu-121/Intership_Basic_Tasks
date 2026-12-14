async function calculate(operation) {
  const aVal = document.getElementById("numA").value;
  const bVal = document.getElementById("numB").value;
  const output = document.getElementById("output");
  output.className = "output";

  if (aVal === "" || bVal === "") {
    output.className = "output error";
    output.textContent = "Please enter both numbers";
    return;
  }

  try {
    const res = await fetch("/" + operation, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ a: Number(aVal), b: Number(bVal) })
    });
    const data = await res.json();
    if (!res.ok) {
      output.className = "output error";
      output.textContent = data.detail || "Invalid request";
      return;
    }
    output.textContent = "Result: " + data.result;
  } catch (err) {
    output.className = "output error";
    output.textContent = "Request failed";
  }
}
