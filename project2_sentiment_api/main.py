from contextlib import asynccontextmanager
from pathlib import Path
from typing import Optional
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from transformers import pipeline

BASE_DIR = Path(__file__).resolve().parent
ml_models = {}


@asynccontextmanager
async def lifespan(app: FastAPI):
    ml_models["sentiment"] = pipeline(
        "sentiment-analysis",
        model="distilbert-base-uncased-finetuned-sst-2-english",
    )
    yield
    ml_models.clear()


app = FastAPI(lifespan=lifespan)
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")


@app.get("/")
def home():
    return FileResponse(BASE_DIR / "static" / "index.html")


class PredictRequest(BaseModel):
    text: Optional[str] = None
    texts: Optional[list[str]] = None


@app.post("/predict")
def predict(data: PredictRequest):
    classifier = ml_models.get("sentiment")
    if classifier is None:
        raise HTTPException(status_code=503, detail="Model is not loaded")

    if data.text is not None and data.texts is not None:
        raise HTTPException(status_code=400, detail="Provide either 'text' or 'texts', not both")

    if data.text is not None:
        cleaned = data.text.strip()
        if not cleaned:
            raise HTTPException(status_code=400, detail="Text cannot be empty")
        result = classifier(cleaned)[0]
        return {"label": result["label"], "score": round(float(result["score"]), 4)}

    if data.texts is not None:
        if len(data.texts) == 0:
            raise HTTPException(status_code=400, detail="Texts list cannot be empty")
        cleaned_texts = [t.strip() for t in data.texts]
        if any(not t for t in cleaned_texts):
            raise HTTPException(status_code=400, detail="Texts list cannot contain empty strings")
        results = classifier(cleaned_texts)
        predictions = [
            {"label": item["label"], "score": round(float(item["score"]), 4)}
            for item in results
        ]
        return {"predictions": predictions}

    raise HTTPException(status_code=400, detail="Provide 'text' or 'texts'")
