import re

import requests

from schema import Resume

OLLAMA_URL = "http://localhost:11434/api/chat"

SYSTEM_PROMPT = (
    "You extract information from resumes. Fill in EVERY field you can find: "
    "name, email, phone, location, the summary section, every single skill, "
    "all work experience, and education including the graduation year. "
    "Only use information that appears in the resume text. "
    "Use null only if something is truly not in the text. Never invent details."
)

EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
PHONE_RE = re.compile(r"\+?\d[\d\s-]{8,}\d")


def fill_gaps(resume: Resume, text: str) -> Resume:
    """Backup plan: find email/phone with patterns if the LLM missed them."""
    if not resume.email and (match := EMAIL_RE.search(text)):
        resume.email = match.group()
    if not resume.phone and (match := PHONE_RE.search(text)):
        resume.phone = match.group().strip()
    return resume


def extract_resume(text: str, model: str = "llama3.2") -> Resume:
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"Resume text:\n\n{text}"},
        ],
        "format": Resume.model_json_schema(),
        "stream": False,
        "options": {"temperature": 0, "num_ctx": 8192, "num_predict": 2000, "repeat_penalty": 1.1},
    }

    try:
        response = requests.post(OLLAMA_URL, json=payload, timeout=300)
    except requests.ConnectionError:
        raise SystemExit("Can't reach Ollama. Is it running? Try: ollama serve")

    if response.status_code == 404:
        raise SystemExit(f"Model '{model}' not found. Download it with: ollama pull {model}")
    response.raise_for_status()

    content = response.json()["message"]["content"]
    resume = Resume.model_validate_json(content)
    return fill_gaps(resume, text)

def ask_resume(text: str, question: str, model: str = "llama3.2") -> str:
    payload = {
        "model": model,
        "messages": [
            {
                "role": "system",
                "content": (
                    "You answer questions about a resume. "
                    "Use ONLY the resume text provided. "
                    "If the answer is not in the resume, say you cannot find it. "
                    "Be brief."
                ),
            },
            {"role": "user", "content": f"Resume:\n\n{text}\n\nQuestion: {question}"},
        ],
        "stream": False,
        "keep_alive": "30m",
        "options": {"temperature": 0, "num_ctx": 8192, "num_predict": 300},
    }
    response = requests.post(OLLAMA_URL, json=payload, timeout=300)
    response.raise_for_status()
    return response.json()["message"]["content"]

def jobs_in_year(resume: Resume, year: int) -> list:
    matches = []
    for job in resume.experience:
        start = re.search(r"\d{4}", job.start_date or "")
        if not start:
            continue
        start_year = int(start.group())
        end_text = job.end_date or ""
        if "present" in end_text.lower():
            end_year = 9999
        else:
            end = re.search(r"\d{4}", end_text)
            end_year = int(end.group()) if end else start_year
        if start_year <= year <= end_year:
            matches.append(job)
    return matches