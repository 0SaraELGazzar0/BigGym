import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "output"
PAGES_FILE = OUTPUT_DIR / "pages.jsonl"
CHUNKS_FILE = OUTPUT_DIR / "chunks.jsonl"

MIN_WORDS = 20

CHUNK_SIZE = 1000
CHUNK_OVERLAP = 150
MIN_CHUNK_CHARS = 80

CHROMA_DIR = BASE_DIR / "chroma_db"
COLLECTION_NAME = "gym_books"
EMBEDDING_MODEL = "intfloat/multilingual-e5-small"

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_BASE_URL = "https://api.groq.com/openai/v1"
LLM_MODEL = "openai/gpt-oss-120b"