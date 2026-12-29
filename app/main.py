from fastapi import FastAPI, HTTPException
from openai import OpenAIError
from pydantic import BaseModel, Field

from app.rag import answer

app = FastAPI(title="BigGym Assistant")


class Question(BaseModel):
    question: str = Field(min_length=2, max_length=500)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/ask")
def ask(data: Question):
    try:
        return answer(data.question)
    except OpenAIError as error:
        print("Groq error:", error)
        raise HTTPException(503, "الخدمة مشغولة دلوقتي، جرّبي تاني بعد شوية")