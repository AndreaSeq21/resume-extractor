"""
extract.py - the command-line entry point. Ties everything together:

    file -> loader (text) -> llm (JSON) -> validated -> saved to output/

Usage:
    python extract.py samples/sample_resume.txt
    python extract.py my_resumes/            # a whole folder
    python extract.py cv.pdf --model llama3.1
"""
import argparse
import json
from pathlib import Path

from llm import extract_resume
from loader import SUPPORTED, load_text


def collect_files(target: Path) -> list[Path]:
    if target.is_dir():
        return sorted(p for p in target.iterdir() if p.suffix.lower() in SUPPORTED)
    return [target]


def main() -> None:
    parser = argparse.ArgumentParser(description="Extract structured data from resumes with a local LLM.")
    parser.add_argument("input", help="A resume file or a folder of resumes")
    parser.add_argument("--model", default="llama3.2", help="Ollama model name (default: llama3.2)")
    parser.add_argument("--out", default="output", help="Folder to save JSON results (default: output)")
    args = parser.parse_args()

    out_dir = Path(args.out)
    out_dir.mkdir(exist_ok=True)

    files = collect_files(Path(args.input))
    if not files:
        raise SystemExit("No supported files found.")

    for file in files:
        print(f"Processing {file.name} ...")
        try:
            text = load_text(file)
            resume = extract_resume(text, model=args.model)
        except ValueError as err:
            print(f"  Skipped: {err}")
            continue

        out_file = out_dir / f"{file.stem}.json"
        out_file.write_text(json.dumps(resume.model_dump(), indent=2), encoding="utf-8")
        print(f"  Saved -> {out_file}  ({resume.name}, {len(resume.skills)} skills)")


if __name__ == "__main__":
    main()
