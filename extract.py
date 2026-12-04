import json
import os
import sys

from google import genai
from google.genai import types

from reader import ResumeError, read_resume

MODEL = "gemini-3.5-flash-lite"  
PROMPT_FILE = "prompt_v1.txt"
RESUME_DIR = "resumes"
OUT_DIR = "extractions"

client = genai.Client()  
SYSTEM_PROMPT = open(PROMPT_FILE, encoding="utf-8").read()


def extract(text: str) -> dict:
    resp = client.models.generate_content(
        model=MODEL,
        contents=text,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            temperature=0,
            response_mime_type="application/json",
        ),
    )
    return json.loads(resp.text)


def run_one(path: str) -> None:
    name = os.path.basename(path)
    try:
        text = read_resume(path)
    except ResumeError as e:
        print(f"{name}: skipped - {e}")
        return
    try:
        data = extract(text)
    except Exception as e:
        print(f"{name}: FAILED - {e}")
        return
    os.makedirs(OUT_DIR, exist_ok=True)
    out = os.path.join(OUT_DIR, os.path.splitext(name)[0] + ".json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    print(f"{name}: OK -> {out}")
    if len(sys.argv) > 1: 
        print(json.dumps(data, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    if len(sys.argv) > 1:
        run_one(sys.argv[1])
    else:
        for n in sorted(os.listdir(RESUME_DIR)):
            run_one(os.path.join(RESUME_DIR, n))
