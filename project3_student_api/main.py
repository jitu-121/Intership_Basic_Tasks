from pathlib import Path
from typing import Optional
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

app = FastAPI()
BASE_DIR = Path(__file__).resolve().parent
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")

students: list[dict] = []


@app.get("/")
def home():
    return FileResponse(BASE_DIR / "static" / "index.html")


class Student(BaseModel):
    id: int = Field(gt=0)
    name: str = Field(min_length=1)
    age: int = Field(gt=0)
    course: str = Field(min_length=1)


class StudentUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1)
    age: Optional[int] = Field(default=None, gt=0)
    course: Optional[str] = Field(default=None, min_length=1)


def find_student_index(student_id: int) -> int:
    for index, student in enumerate(students):
        if student["id"] == student_id:
            return index
    return -1


@app.post("/students", status_code=201)
def create_student(student: Student):
    if not student.name.strip() or not student.course.strip():
        raise HTTPException(status_code=400, detail="Name and course cannot be blank")
    if find_student_index(student.id) != -1:
        raise HTTPException(status_code=409, detail="Student with this ID already exists")
    record = {
        "id": student.id,
        "name": student.name.strip(),
        "age": student.age,
        "course": student.course.strip(),
    }
    students.append(record)
    return record


@app.get("/students")
def get_students(
    name: Optional[str] = Query(default=None),
    sort_by: Optional[str] = Query(default=None),
    order: str = Query(default="asc"),
):
    result = list(students)
    if name is not None:
        query = name.strip().lower()
        result = [s for s in result if query in s["name"].lower()]
    if sort_by == "age":
        if order not in ("asc", "desc"):
            raise HTTPException(status_code=400, detail="Order must be 'asc' or 'desc'")
        result = sorted(result, key=lambda s: s["age"], reverse=(order == "desc"))
    elif sort_by is not None:
        raise HTTPException(status_code=400, detail="Invalid sort_by field")
    return result


@app.get("/students/{student_id}")
def get_student(student_id: int):
    index = find_student_index(student_id)
    if index == -1:
        raise HTTPException(status_code=404, detail="Student not found")
    return students[index]


@app.put("/students/{student_id}")
def update_student(student_id: int, data: StudentUpdate):
    index = find_student_index(student_id)
    if index == -1:
        raise HTTPException(status_code=404, detail="Student not found")
    student = students[index]
    if data.name is not None:
        if not data.name.strip():
            raise HTTPException(status_code=400, detail="Name cannot be blank")
        student["name"] = data.name.strip()
    if data.age is not None:
        student["age"] = data.age
    if data.course is not None:
        if not data.course.strip():
            raise HTTPException(status_code=400, detail="Course cannot be blank")
        student["course"] = data.course.strip()
    return student


@app.delete("/students/{student_id}")
def delete_student(student_id: int):
    index = find_student_index(student_id)
    if index == -1:
        raise HTTPException(status_code=404, detail="Student not found")
    deleted = students.pop(index)
    return {"message": "Student deleted", "student": deleted}
