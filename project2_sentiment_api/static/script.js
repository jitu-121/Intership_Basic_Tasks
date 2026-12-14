async function predictSingle() {
  const text = document.getElementById("singleText").value;
  const output = document.getElementById("singleOutput");
  output.className = "output";
  output.textContent = "Analyzing...";

  try {
    const res = await fetch("/predict", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text: text })
    });
    const data = await res.json();
    if (!res.ok) {
      output.className = "output error";
      output.textContent = data.detail || "Invalid input";
      return;
    }
    output.textContent = "Label: " + data.label + " | Score: " + data.score;
  } catch (err) {
    output.className = "output error";
    output.textContent = "Request failed";
  }
}

async function predictBatch() {
  const raw = document.getElementById("batchText").value;
  const lines = raw.split("\n").map(line => line.trim()).filter(line => line.length > 0);
  const output = document.getElementById("batchOutput");
  output.className = "output";
  output.textContent = "Analyzing...";

  try {
    const res = await fetch("/predict", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ texts: lines })
    });
    const data = await res.json();
    if (!res.ok) {
      output.className = "output error";
      output.textContent = data.detail || "Invalid input";
      return;
    }
    output.innerHTML = "";
    const ul = document.createElement("ul");
    data.predictions.forEach((item, index) => {
      const li = document.createElement("li");
      li.textContent = lines[index] + " -> " + item.label + " (" + item.score + ")";
      ul.appendChild(li);
    });
    output.appendChild(ul);
  } catch (err) {
    output.className = "output error";
    output.textContent = "Request failed";
  }
}
