import re

from openai import OpenAI

from app.config import GROQ_API_KEY, GROQ_BASE_URL, LLM_MODEL
from app.search import search

client = OpenAI(api_key=GROQ_API_KEY, base_url=GROQ_BASE_URL)

TRANSLATE_PROMPT = """Translate the user's question into a short English search query.
Keep only the topic the user asked about. Do not add words like "book" or "training"
unless the user said them. Reply with the query only.

Example: عايزة تمرين للترايسبس -> triceps exercise"""

ANSWER_PROMPT = """You are a gym assistant. Answer using ONLY the book passages provided.

Rules:
- Write the whole answer in the "Answer language", even if the question is in another language.
- In Arabic answers, use simple, clear Arabic and keep exercise names in English with a short Arabic explanation.
- In Arabic answers, translate body parts and directions exactly (fingers = صوابع, elbow = كوع, to the sides = للجنب).
- barbell = بار, dumbbell = دمبل, exercise tubing = أستك مقاومة.
- Passages may describe different versions of an exercise (barbell, dumbbell, tubing, machine). Never mix their steps.
- Explain ONE version only and name its equipment first.
- Put the passage number after each fact, each in its own brackets, like [1] [2].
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


LANGUAGES = {"ar": "Arabic", "en": "English"}


def answer(question, language="ar"):
    # 1) ترجم السؤال للإنجليزي
    query = ask_llm(TRANSLATE_PROMPT, question)

    # 2) هات أقرب 4 حتت من الكتابين
    results = search(query)

    # 3) ادي الحتت والسؤال للموديل يكتب الإجابة
    context = build_context(results)
    text = ask_llm(
        ANSWER_PROMPT,
        f"Passages:\n{context}\n\nQuestion: {question}\n\n"
        f"Answer language: {LANGUAGES[language]}",
    )

    # 4) اعرض بس المصادر اللي الإجابة استخدمتها
    cited = {int(n) for n in re.findall(r"\[(\d+)\]", text)}

    return {
        "query": query,
        "answer": text,
        "sources": [
            {"number": i, "source": r["source"], "page": r["page"]}
            for i, r in enumerate(results, start=1)
            if i in cited
        ],
    }


if __name__ == "__main__":
    questions = [
        "عايزة تمرين للترايسبس",
        "ارتاح قد ايه بين المجموعات؟",
        "ازاي اعمل سكوات صح؟",
        "ركبتي بتوجعني، اعمل ايه تمرين؟",
        "ايه احسن موبايل اشتريه؟",
    ]
    for question in questions:
        result = answer(question)
        print("\n#####", question)
        print("Search query:", result["query"])
        print(result["answer"])
        for s in result["sources"]:
            print(f"  [{s['number']}] {s['source'][:8]} | page {s['page']}")
