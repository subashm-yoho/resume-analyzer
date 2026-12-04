import json
import sys
import time
from typing import List

from google.genai import types
from pydantic import BaseModel, Field

from extract import MODEL, client

MATCH_PROMPT = open("match_prompt_v1.txt", encoding="utf-8").read()


class MatchResult(BaseModel):
    score: int = Field(ge=0, le=100)
    matched_skills: List[str]
    missing_skills: List[str]
    reasoning: str


def load_resume(name: str) -> dict:
    with open(f"extractions/{name}.json", encoding="utf-8") as f:
        data = json.load(f)
    data.pop("candidate_name", None) 
    return data


def load_job(name: str) -> str:
    with open(f"jobs/{name}.txt", encoding="utf-8") as f:
        return f.read()


def match(resume_data: dict, job_text: str) -> MatchResult:
    content = (
        "JOB DESCRIPTION:\n" + job_text
        + "\n\nCANDIDATE (extracted resume data):\n"
        + json.dumps(resume_data, indent=2, ensure_ascii=False)
    )
    last_err = None
    for attempt in range(1, 4):
        try:
            resp = client.models.generate_content(
                model=MODEL,
                contents=content,
                config=types.GenerateContentConfig(
                    system_instruction=MATCH_PROMPT,
                    temperature=0,
                    response_mime_type="application/json",
                ),
            )
            return MatchResult.model_validate_json(resp.text)
        except Exception as e:  
            last_err = e
            print(f"  attempt {attempt} failed: {str(e)[:80]}")
            time.sleep(5 * attempt)
    raise RuntimeError(f"match failed after 3 attempts: {last_err}")


if __name__ == "__main__":
    resume = sys.argv[1] if len(sys.argv) > 1 else "resume_01"
    job = sys.argv[2] if len(sys.argv) > 2 else "python_developer"
    result = match(load_resume(resume), load_job(job))
    print(f"{resume} vs {job}")
    print(json.dumps(result.model_dump(), indent=2, ensure_ascii=False))
