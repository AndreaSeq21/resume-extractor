import sys

from loader import load_text


def chunk_text(text, size=600, overlap=100):
    chunks = []
    start = 0
    while start < len(text):
        chunks.append(text[start:start + size])
        start += size - overlap
    return chunks


text = load_text(sys.argv[1])
chunks = chunk_text(text)

print(f"{len(text)} characters -> {len(chunks)} chunks\n")
for i, chunk in enumerate(chunks[:3]):
    print(f"--- chunk {i} ---")
    print(chunk)
    print()