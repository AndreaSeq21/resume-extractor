import sys
from pathlib import Path

import chromadb
import requests

from llm import OLLAMA_URL
from loader import load_text

EMBED_URL = "http://localhost:11434/api/embed"

client = chromadb.PersistentClient(path="chroma_db")
collection = client.get_or_create_collection("resumes", metadata={"hnsw:space": "cosine"})


def embed(texts):
    r = requests.post(EMBED_URL, json={"model": "nomic-embed-text", "input": texts}, timeout=120)
    r.raise_for_status()
    return r.json()["embeddings"]


def chunk_text(text, size=600, overlap=100):
    chunks, start = [], 0
    while start < len(text):
        chunks.append(text[start:start + size])
        start += size - overlap
    return chunks


def ingest(folder):
    for file in sorted(Path(folder).iterdir()):
        if file.suffix.lower() not in (".pdf", ".docx", ".txt"):
            continue
        chunks = chunk_text(load_text(file))
        collection.upsert(
            ids=[f"{file.name}-{i}" for i in range(len(chunks))],
            documents=chunks,
            embeddings=embed(chunks),
            metadatas=[{"source": file.name}] * len(chunks),
        )
        print(f"Stored {len(chunks)} chunks from {file.name}")


def ask(question, k=4):
    results = collection.query(query_embeddings=embed([question]), n_results=k)
    chunks = results["documents"][0]
    sources = [m["source"] for m in results["metadatas"][0]]

    print("\nRetrieved chunks:")
    for chunk, source, dist in zip(chunks, sources, results["distances"][0]):
        print(f"  [{source}] distance {dist:.3f}: {chunk[:80]!r}")

    context = "\n\n".join(f"[Source: {s}]\n{c}" for s, c in zip(sources, chunks))
    payload = {
        "model": "llama3.2",
        "messages": [
            {"role": "system", "content": (
                "Answer using ONLY the resume excerpts provided. "
                "Name the source file for each claim. "
                "If the excerpts don't contain the answer, say so. Be brief.")},
            {"role": "user", "content": f"Excerpts:\n\n{context}\n\nQuestion: {question}"},
        ],
        "stream": False,
        "options": {"temperature": 0, "num_ctx": 8192, "num_predict": 300},
    }
    r = requests.post(OLLAMA_URL, json=payload, timeout=300)
    r.raise_for_status()
    return r.json()["message"]["content"]


if __name__ == "__main__":
    if sys.argv[1] == "ingest":
        ingest(sys.argv[2])
    elif sys.argv[1] == "ask":
        print("\nAnswer:", ask(sys.argv[2]))