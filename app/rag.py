from openai import OpenAI

from app.config import GROQ_API_KEY, GROQ_BASE_URL, LLM_MODEL
from app.search import search

client = OpenAI(api_key=GROQ_API_KEY, base_url=GROQ_BASE_URL)

TRANSLATE_PROMPT = """Turn the user's question into a short English search query
for strength training books. Reply with the query only."""

ANSWER_PROMPT = """You are a gym assistant. Answer using ONLY the book passages provided.

Rules:
- Answer in the same language as the question. If it is Arabic, use simple Egyptian Arabic.
- Put the passage number after each fact, like [1] or [2].
- If the passages do not contain the answer, say you could not find it in the books. Do not guess.
- If the user mentions pain or an injury, advise them to see a doctor before training.
- Keep the answer short and clear."""


def ask_llm(system, user):
    response = client.chat.completions.create(
        model=LLM_MODEL,
        temperature=0,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
    )
    return response.choices[0].message.content.strip()


def build_context(results):
    parts = []
    for i, r in enumerate(results, start=1):
        parts.append(f"[{i}] {r['title']}\n{r['text']}")
    return "\n\n".join(parts)


def answer(question):
    query = ask_llm(TRANSLATE_PROMPT, question)
    results = search(query)
    context = build_context(results)
    text = ask_llm(ANSWER_PROMPT, f"Passages:\n{context}\n\nQuestion: {question}")

    return {
        "query": query,
        "answer": text,
        "sources": [
            {"number": i, "source": r["source"], "page": r["page"]}
            for i, r in enumerate(results, start=1)
        ],
    }


if __name__ == "__main__":
    questions = [
        "عايزة تمرين للترايسبس",
        "ارتاح قد ايه بين المجموعات؟",
        "ايه احسن موبايل اشتريه؟",
    ]
    for question in questions:
        result = answer(question)
        print("\n#####", question)
        print("Search query:", result["query"])
        print(result["answer"])
        for s in result["sources"]:
            print(f"  [{s['number']}] {s['source'][:8]} | page {s['page']}")