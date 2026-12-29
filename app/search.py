import chromadb
from sentence_transformers import SentenceTransformer

from app.config import CHROMA_DIR, COLLECTION_NAME, EMBEDDING_MODEL

model = SentenceTransformer(EMBEDDING_MODEL)
client = chromadb.PersistentClient(path=str(CHROMA_DIR))
collection = client.get_collection(COLLECTION_NAME)


def search(question, k=4):
    vector = model.encode(f"query: {question}", normalize_embeddings=True)
    result = collection.query(query_embeddings=[vector.tolist()], n_results=k)

    return [
        {"text": text, "score": round(1 - distance, 3), **meta}
        for text, meta, distance in zip(
            result["documents"][0], result["metadatas"][0], result["distances"][0]
        )
    ]


if __name__ == "__main__":
    questions = [
        "triceps exercise",
        "how to do a squat",
        "how to protect my back during deadlift",
        "how long should I rest between sets",
    ]
    for question in questions:
        print("\n#####", question)
        for r in search(question):
            print(r["score"], "|", r["source"][:8], "| page", r["page"], "|", r["title"][:40])
            print("    ", r["text"][:120].replace("\n", " "))