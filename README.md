# Resume Extractor

Extract structured data (name, contact, skills, experience, education) from resumes
using a **free local LLM** running in [Ollama](https://ollama.com). No API keys, and
resumes never leave your machine.

## How it works

```
resume.pdf ──► loader.py ──► plain text ──► llm.py ──► Ollama (llama3.2) ──► JSON
                                                                        │
                                       output/resume.json ◄── schema.py validates
```

| File | Job |
|------|-----|
| `loader.py` | Reads PDF / DOCX / TXT and returns plain text. LLMs only understand text. |
| `schema.py` | Defines the fields we want, using Pydantic. Also checks the LLM's answer. |
| `llm.py` | Sends text + schema to Ollama. Ollama forces the model to reply in that JSON shape. |
| `extract.py` | Command-line tool that runs the whole pipeline and saves results. |

**Key ideas**
- We are not *training* an LLM. We use an existing one and give it clear instructions
  plus a schema. This is how most real-world document extraction works.
- `temperature: 0` makes answers consistent instead of creative.
- The system prompt tells the model not to invent missing details. Small models can
  still make mistakes, so always spot-check results.

## Setup

1. **Install Ollama** from https://ollama.com/download, then download a model:
   ```bash
   ollama pull llama3.2
   ```
2. **Create a virtual environment** (an isolated space for this project's packages):
   ```bash
   python -m venv .venv
   # Windows:      .venv\Scripts\activate
   # Mac / Linux:  source .venv/bin/activate
   ```
3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

## Usage

```bash
python extract.py samples/sample_resume.txt     # one file
python extract.py resumes/                      # a whole folder
python extract.py cv.pdf --model llama3.1       # a different model
```

Results are saved in `output/` as JSON.

## Limitations / ideas to extend
- Scanned (image-only) PDFs need OCR, e.g. with `pytesseract`.
- Try bigger models (`llama3.1:8b`, `qwen2.5`) for better accuracy.
- Add a web UI with Streamlit, or export results to CSV.

## Privacy
`output/` and `resumes/` are in `.gitignore` so personal data is never pushed to GitHub.
