import json
import re

from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.config import (
    CHUNK_OVERLAP,
    CHUNK_SIZE,
    CHUNKS_FILE,
    MIN_CHUNK_CHARS,
    PAGES_FILE,
)


def clean_text(text, vocab):
    # 1) move- ment -> movement , sport- specific -> sport-specific
    def fix_hyphen(match):
        first, second = match.group(1), match.group(2)
        joined = first + second
        return joined if joined.lower() in vocab else f"{first}-{second}"

    text = re.sub(r"([A-Za-z]+)- ([a-z]+)", fix_hyphen, text)

    # 2) HYPeReXtenSion -> hyperextension
    text = re.sub(
        r"\b[A-Za-z]*[a-z][A-Z][A-Za-z]*\b", lambda m: m.group().lower(), text
    )

    # 3) remove the ❚ symbol and lines that are only a page number
    text = text.replace("❚", "")
    lines = [line.strip() for line in text.split("\n")]
    return "\n".join(line for line in lines if line and not line.isdigit())


def is_useful(piece):
    """Skip pieces that are only labels from a drawing (no real sentence)."""
    return len(piece) >= MIN_CHUNK_CHARS and re.search(r"[.?!:]", piece)


def get_title(page, previous):
    """Maran: the exercise name is the first line of the left page.
    The right page (CHAPTER ...) continues the same exercise."""
    if not page["source"].startswith("maran"):
        return ""
    is_right_page = "CHAPTER" in page["text"][:120]
    if is_right_page and previous and previous["source"] == page["source"]:
        return previous["title"]
    return page["text"].split("\n")[0][:80]


def main():
    with PAGES_FILE.open(encoding="utf-8") as f:
        pages = [json.loads(line) for line in f]

    vocab = {w.lower() for p in pages for w in re.findall(r"[A-Za-z]+", p["text"])}
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=["\n", ". ", " ", ""],
    )

    chunks = []
    skipped = 0
    previous = None
    for page in pages:
        page["text"] = clean_text(page["text"], vocab)
        page["title"] = get_title(page, previous)
        previous = page

        for i, piece in enumerate(splitter.split_text(page["text"])):
            if not is_useful(piece):
                skipped += 1
                continue
            chunks.append(
                {
                    "id": f"{page['source']}-p{page['page']}-c{i}",
                    "source": page["source"],
                    "page": page["page"],
                    "title": page["title"],
                    "text": piece,
                }
            )

    # ===== الجديد: لو مفيش حتت، اطبع رسالة واخرج =====
    if not chunks:
        print("No chunks found. Check pages.jsonl and run app.ingest first.")
        return

    with CHUNKS_FILE.open("w", encoding="utf-8") as f:
        for chunk in chunks:
            f.write(json.dumps(chunk, ensure_ascii=False) + "\n")

    lengths = [len(c["text"]) for c in chunks]
    print("Pages:", len(pages))
    print("Chunks:", len(chunks), "| Skipped:", skipped)
    print("Average length:", sum(lengths) // len(lengths), "| Max:", max(lengths))

    for i in (100, 700):
        # ===== الجديد: اطبع العينة بس لو موجودة =====
        if i < len(chunks):
            c = chunks[i]
            print(f"\n===== {c['id']} | title: {c['title']}")
            print(c["text"])


if __name__ == "__main__":
    main()