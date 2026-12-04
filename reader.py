import os
import re
import sys
from collections import Counter

import fitz 
import tiktoken

ENC = tiktoken.get_encoding("cl100k_base")  

PAGE_NUM = re.compile(r"^\s*(page\s*)?\d+(\s*(of|/)\s*\d+)?\s*$", re.IGNORECASE)


class ResumeError(Exception):
    """Raised for empty / scanned / unsupported files."""


def clean_text(text: str) -> str:
    lines = []
    for line in text.splitlines():
        line = re.sub(r"[ \t]+", " ", line).strip()  
        if PAGE_NUM.match(line):                     
            continue
        lines.append(line)
    text = "\n".join(lines)
    return re.sub(r"\n{3,}", "\n\n", text).strip()    


def remove_repeated_headers(pages: list[str]) -> list[str]:
    """Drop first/last lines that repeat on most pages (headers/footers)."""
    if len(pages) < 2:
        return pages
    edge = Counter()
    for p in pages:
        ls = [l.strip() for l in p.splitlines() if l.strip()]
        for l in set(ls[:2] + ls[-2:]):
            edge[l] += 1
    repeated = {l for l, c in edge.items() if c >= max(2, len(pages) * 0.6)}
    return ["\n".join(l for l in p.splitlines() if l.strip() not in repeated) for p in pages]


def read_resume(path: str) -> str:
    ext = os.path.splitext(path)[1].lower()
    if ext == ".pdf":
        with fitz.open(path) as doc:
            pages = [page.get_text() for page in doc]
        raw = "\n".join(remove_repeated_headers(pages))
    elif ext in (".txt", ".md"):
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            raw = f.read()
    else:
        raise ResumeError(f"unsupported file type ({ext})")

    text = clean_text(raw)
    if not text:
        raise ResumeError("no text found (scanned file)")
    return text


def count_tokens(text: str) -> int:
    return len(ENC.encode(text))


if __name__ == "__main__":
    folder = sys.argv[1] if len(sys.argv) > 1 else "resumes"
    for name in sorted(os.listdir(folder)):
        path = os.path.join(folder, name)
        if not os.path.isfile(path):
            continue
        try:
            text = read_resume(path)
            print(f"{name}: {len(text)} characters, {count_tokens(text)} tokens")
        except ResumeError as e:
            print(f"{name}: Error - {e}")
        except Exception as e:  # corrupted pdf etc.
            print(f"{name}: Error - could not read file ({e})")
