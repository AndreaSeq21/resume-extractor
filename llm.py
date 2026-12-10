"""
llm.py - sends resume text to a local LLM running in Ollama and
gets structured JSON back.

Ollama runs a small HTTP server on your machine (port 11434).
We POST the text plus our JSON schema, and Ollama forces the
model to answer in exactly that shape ("structured outputs").
"""
import requests

from schema import Resume

OLLAMA_URL = "http://localhost:11434/api/chat"

SYSTEM_PROMPT = (
    "You extract information from resumes. "
    "Only use information that appears in the resume text. "
    "If a field is missing, leave it null or empty. Never invent details."
)


def extract_resume(text: str, model: str = "llama3.2") -> Resume:
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"Resume text:\n\n{text}"},
        ],
        "format": Resume.model_json_schema(),  # the shape we want back
        "stream": False,                        # wait for the full answer
        "options": {"temperature": 0},          # be consistent, not creative
    }

    try:
        response = requests.post(OLLAMA_URL, json=payload, timeout=300)
    except requests.ConnectionError:
        raise SystemExit("Can't reach Ollama. Is it running? Try: ollama serve")

    if response.status_code == 404:
        raise SystemExit(f"Model '{model}' not found. Download it with: ollama pull {model}")
    response.raise_for_status()

    content = response.json()["message"]["content"]
    # Validation: raises an error if the JSON doesn't match our schema.
    return Resume.model_validate_json(content)
