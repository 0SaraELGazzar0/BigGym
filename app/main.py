from typing import Literal

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from openai import OpenAIError
from pydantic import BaseModel, Field

from app.config import BASE_DIR
from app.rag import answer

app = FastAPI(title="BigGym Assistant")


class Question(BaseModel):
    question: str = Field(min_length=2, max_length=500)
    language: Literal["ar", "en"] = "ar"


@app.get("/")
def home():
    return FileResponse(BASE_DIR / "static" / "index.html")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/ask")
def ask(data: Question):
    try:
        return answer(data.question, data.language)
    except OpenAIError as error:
        print("Groq error:", error)
        raise HTTPException(503, "الخدمة مشغولة دلوقتي، جرّب تاني بعد شوية")
