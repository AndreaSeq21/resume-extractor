import math

import requests


def embed(texts):
    r = requests.post(
        "http://localhost:11434/api/embed",
        json={"model": "nomic-embed-text", "input": texts},
        timeout=120,
    )
    r.raise_for_status()
    return r.json()["embeddings"]


def cosine(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    return dot / (math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(y * y for y in b)))


query = "Who has experience with Kafka?"
chunks = [
    "Built real-time data flows using Kafka and Spring Boot",
    "Designed REST and SOAP APIs for ERP systems",
    "I enjoy hiking and pizza on weekends",
]

vectors = embed([query] + chunks)
for chunk, vec in zip(chunks, vectors[1:]):
    print(f"{cosine(vectors[0], vec):.3f}  {chunk}")
print("each vector has", len(vectors[0]), "numbers")