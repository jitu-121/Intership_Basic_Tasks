from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

app = FastAPI()
BASE_DIR = Path(__file__).resolve().parent
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")


@app.get("/")
def home():
    return FileResponse(BASE_DIR / "static" / "index.html")


class NumbersInput(BaseModel):
    a: int | float
    b: int | float


@app.post("/add")
def add(data: NumbersInput):
    return {"result": data.a + data.b}


@app.post("/subtract")
def subtract(data: NumbersInput):
    return {"result": data.a - data.b}


@app.post("/multiply")
def multiply(data: NumbersInput):
    return {"result": data.a * data.b}


@app.post("/divide")
def divide(data: NumbersInput):
    if data.b == 0:
        raise HTTPException(status_code=400, detail="Division by zero is not allowed")
    return {"result": data.a / data.b}
