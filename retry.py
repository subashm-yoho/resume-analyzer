import json

from google.genai import types
from pydantic import ValidationError

from extract import MODEL, SYSTEM_PROMPT, client
from models import ResumeData
from reader import read_resume

MAX_ATTEMPTS = 3
LOG_FILE = "attempts.log"


def log(msg: str) -> None:
    print(msg)
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(msg + "\n")


def extract_with_retry(text: str, label: str) -> dict:
    if not text.strip():
        log(f"[{label}] Rejected: empty resume, no LLM call")
        return {"status": "failed", "attempts": 0, "error": "Empty resume - no text to extract"}

    contents = [types.Content(role="user", parts=[types.Part(text=text)])]
    last_error = ""

    for attempt in range(1, MAX_ATTEMPTS + 1):
        try:
            resp = client.models.generate_content(
                model=MODEL,
                contents=contents,
                config=types.GenerateContentConfig(
                    system_instruction=SYSTEM_PROMPT,
                    temperature=0,
                    response_mime_type="application/json",
                ),
            )
        except Exception as e:
            log(f"[{label}] Attempt {attempt}: API error ({e})")
            return {"status": "failed", "attempts": attempt, "error": f"API error: {e}"}

        raw = resp.text or ""
        u = resp.usage_metadata
        tokens = f"tokens in={u.prompt_token_count}, out={u.candidates_token_count}"

        try:
            data = ResumeData.model_validate_json(raw)
            log(f"[{label}] Attempt {attempt}: success ({tokens})")
            return {"status": "success", "attempts": attempt, "data": data.model_dump()}
        except ValidationError as e:
            last_error = "; ".join(
                f"{'.'.join(str(p) for p in x['loc'])}: {x['msg']}" for x in e.errors()
            )
            log(f"[{label}] Attempt {attempt}: validation error ({last_error}) ({tokens})")
            # send the error back to the model
            contents.append(types.Content(role="model", parts=[types.Part(text=raw)]))
            contents.append(
                types.Content(
                    role="user",
                    parts=[types.Part(text=f"Your JSON failed validation: {last_error}. Fix it and return ONLY the corrected JSON.")],
                )
            )

    log(f"[{label}] FAILED after {MAX_ATTEMPTS} attempts")
    return {"status": "failed", "attempts": MAX_ATTEMPTS, "error": last_error}


if __name__ == "__main__":
    tests = {
        "messy resume_07": read_resume("resumes/resume_07.txt"),
        "extreme messy": "Ravi. I have been a python developer for 75 years. skills: python",
        "empty resume": "",
    }
    for label, text in tests.items():
        print("-" * 50)
        result = extract_with_retry(text, label)
        print(json.dumps(result, indent=2, ensure_ascii=False))
