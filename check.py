import glob
import json
import sys

from reader import read_resume

name = sys.argv[1] if len(sys.argv) > 1 else "resume_01"
src = glob.glob(f"resumes/{name}.*")[0]
text = read_resume(src)
data = json.load(open(f"extractions/{name}.json", encoding="utf-8"))
low = text.lower()

print("=" * 60)
print(f"ORIGINAL RESUME TEXT ({src})")
print("=" * 60)
print(text)

print()
print("=" * 60)
print("LLM OUTPUT vs RESUME")
print("=" * 60)

n = data.get("candidate_name")
print(f"candidate_name: {n}  ->", "OK" if n and n.lower() in low else "CHECK: not found in resume")

print(f"years_of_experience: {data.get('years_of_experience')}  -> verify manually with the resume")

print("\nskills:")
possible_errors = 0
for s in data.get("skills", []):
    found = s.lower() in low
    possible_errors += 0 if found else 1
    print(f"  - {s}: {'OK' if found else 'CHECK: NOT in resume (invented?)'}")

print("\neducation (verify manually):")
for e in data.get("education", []):
    print(f"  - {e}")

print("\nstrengths (verify manually):")
for s in data.get("strengths", []):
    print(f"  - {s}")

print("\ngaps (verify manually):")
for g in data.get("gaps", []):
    print(f"  - {g}")

print()
print(f"Auto-detected possible invented skills: {possible_errors}")
print("Now count missed skills and wrong values yourself. Total = your error count.")
