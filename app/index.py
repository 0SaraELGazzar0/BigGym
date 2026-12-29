import json

import chromadb
from sentence_transformers import SentenceTransformer

from app.config import CHROMA_DIR, CHUNKS_FILE, COLLECTION_NAME, EMBEDDING_MODEL

BATCH_SIZE = 200


def main():
    with CHUNKS_FILE.open(encoding="utf-8") as f:
        chunks = [json.loads(line) for line in f]

    # 1) حوّل كل حتة لأرقام
    model = SentenceTransformer(EMBEDDING_MODEL)
    texts = [f"passage: {c['title']}\n{c['text']}" for c in chunks]
    embeddings = model.encode(
        texts, normalize_embeddings=True, show_progress_bar=True
    )

    # 2) افتح قاعدة البيانات، وامسح النسخة القديمة لو موجودة
    client = chromadb.PersistentClient(path=str(CHROMA_DIR))
    existing = [c.name for c in client.list_collections()]
    if COLLECTION_NAME in existing:
        client.delete_collection(COLLECTION_NAME)
    collection = client.create_collection(
        COLLECTION_NAME, metadata={"hnsw:space": "cosine"}
    )

    # 3) احفظ 200 حتة في المرة
    for start in range(0, len(chunks), BATCH_SIZE):
        batch = chunks[start : start + BATCH_SIZE]
        collection.add(
            ids=[c["id"] for c in batch],
            embeddings=embeddings[start : start + BATCH_SIZE].tolist(),
            documents=[c["text"] for c in batch],
            metadatas=[
                {"source": c["source"], "page": c["page"], "title": c["title"]}
                for c in batch
            ],
        )

    print("Saved chunks:", collection.count())


if __name__ == "__main__":
    main()