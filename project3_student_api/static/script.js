let editingId = null;

function setStatus(message, isError = false) {
  const status = document.getElementById("status");
  status.className = isError ? "status error" : "status";
  status.textContent = message;
}

function resetForm() {
  editingId = null;
  document.getElementById("studentId").value = "";
  document.getElementById("studentId").disabled = false;
  document.getElementById("studentName").value = "";
  document.getElementById("studentAge").value = "";
  document.getElementById("studentCourse").value = "";
  document.getElementById("saveBtn").textContent = "Add Student";
  document.getElementById("cancelBtn").style.display = "none";
}

function editStudent(student) {
  editingId = student.id;
  document.getElementById("studentId").value = student.id;
  document.getElementById("studentId").disabled = true;
  document.getElementById("studentName").value = student.name;
  document.getElementById("studentAge").value = student.age;
  document.getElementById("studentCourse").value = student.course;
  document.getElementById("saveBtn").textContent = "Update Student";
  document.getElementById("cancelBtn").style.display = "inline-block";
}

async function saveStudent() {
  const id = Number(document.getElementById("studentId").value);
  const name = document.getElementById("studentName").value;
  const age = Number(document.getElementById("studentAge").value);
  const course = document.getElementById("studentCourse").value;

  try {
    let res;
    if (editingId === null) {
      res = await fetch("/students", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ id, name, age, course })
      });
    } else {
      res = await fetch("/students/" + editingId, {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ name, age, course })
      });
    }
    const data = await res.json();
    if (!res.ok) {
      setStatus(data.detail || "Operation failed", true);
      return;
    }
    setStatus(editingId === null ? "Student added" : "Student updated");
    resetForm();
    loadStudents();
  } catch (err) {
    setStatus("Request failed", true);
  }
}

async function deleteStudent(id) {
  try {
    const res = await fetch("/students/" + id, { method: "DELETE" });
    const data = await res.json();
    if (!res.ok) {
      setStatus(data.detail || "Delete failed", true);
      return;
    }
    setStatus("Student deleted");
    if (editingId === id) {
      resetForm();
    }
    loadStudents();
  } catch (err) {
    setStatus("Request failed", true);
  }
}

async function loadStudents() {
  const name = document.getElementById("searchName").value.trim();
  const sortOrder = document.getElementById("sortOrder").value;
  const params = new URLSearchParams();
  if (name) {
    params.append("name", name);
  }
  if (sortOrder) {
    params.append("sort_by", "age");
    params.append("order", sortOrder);
  }
  const query = params.toString() ? "?" + params.toString() : "";

  try {
    const res = await fetch("/students" + query);
    const students = await res.json();
    const tbody = document.getElementById("studentTable");
    tbody.innerHTML = "";
    students.forEach(student => {
      const tr = document.createElement("tr");
      tr.innerHTML =
        "<td>" + student.id + "</td>" +
        "<td>" + student.name + "</td>" +
        "<td>" + student.age + "</td>" +
        "<td>" + student.course + "</td>" +
        "<td></td>";
      const actionCell = tr.lastElementChild;

      const editBtn = document.createElement("button");
      editBtn.textContent = "Edit";
      editBtn.onclick = () => editStudent(student);
      editBtn.style.marginRight = "6px";

      const delBtn = document.createElement("button");
      delBtn.textContent = "Delete";
      delBtn.className = "danger";
      delBtn.onclick = () => deleteStudent(student.id);

      actionCell.appendChild(editBtn);
      actionCell.appendChild(delBtn);
      tbody.appendChild(tr);
    });
  } catch (err) {
    setStatus("Failed to load students", true);
  }
}

loadStudents();
