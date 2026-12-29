import json

import pymupdf

from app.config import DATA_DIR, MIN_WORDS, OUTPUT_DIR, PAGES_FILE


def extract_pages(pdf_path):
    pages = []
    with pymupdf.open(pdf_path) as doc:
        for page_number, page in enumerate(doc, start=1):
            blocks = page.get_text("blocks")
            texts = [" ".join(b[4].split()) for b in blocks if b[6] == 0]
            text = "\n".join(t for t in texts if t)

            if len(text.split()) >= MIN_WORDS:
                pages.append(
                    {"source": pdf_path.name, "page": page_number, "text": text}
                )
    return pages


def main():
    OUTPUT_DIR.mkdir(exist_ok=True)
    all_pages = []

    for pdf_path in sorted(DATA_DIR.glob("*.pdf")):
        pages = extract_pages(pdf_path)
        print(f"{pdf_path.name}: {len(pages)} pages")
        all_pages.extend(pages)

    with PAGES_FILE.open("w", encoding="utf-8") as f:
        for page in all_pages:
            f.write(json.dumps(page, ensure_ascii=False) + "\n")

    print("Total pages:", len(all_pages))


if __name__ == "__main__":
    main()