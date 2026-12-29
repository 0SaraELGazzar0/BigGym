from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "output"
PAGES_FILE = OUTPUT_DIR / "pages.jsonl"
CHUNKS_FILE = OUTPUT_DIR / "chunks.jsonl"
MIN_WORDS = 20

CHUNK_SIZE = 1000
CHUNK_OVERLAP = 150
MIN_CHUNK_CHARS = 80

