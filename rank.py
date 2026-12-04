import glob
import json
import os

from match import load_job, load_resume, match

JOBS = ["python_developer", "data_analyst"]
resumes = sorted(os.path.splitext(os.path.basename(p))[0] for p in glob.glob("extractions/*.json"))

results = {}
for job in JOBS:
    job_text = load_job(job)
    results[job] = []
    for r in resumes:
        data = load_resume(r)
        runs = []
        for run in (1, 2):
            try:
                runs.append(match(data, job_text))
            except Exception as e:
                print(f"{r} vs {job} run {run}: FAILED ({str(e)[:60]})")
                runs.append(None)
        s1 = runs[0].score if runs[0] else None
        s2 = runs[1].score if runs[1] else None
        print(f"{job:17} {r}: run1={s1} run2={s2}")
        results[job].append({
            "resume": r,
            "score_run1": s1,
            "score_run2": s2,
            "missing_skills": runs[0].missing_skills if runs[0] else [],
            "reasoning": runs[0].reasoning if runs[0] else "",
        })

lines = ["# Resume Ranking", ""]
total = same = 0
for job in JOBS:
    rows = sorted(results[job], key=lambda x: (x["score_run1"] is None, -(x["score_run1"] or 0)))
    lines += [f"## {job}", "", "| Rank | Resume | Score (run 1) | Score (run 2) | Consistent | Missing skills |", "|---|---|---|---|---|---|"]
    for i, row in enumerate(rows, 1):
        ok = row["score_run1"] == row["score_run2"]
        total += 1
        same += ok
        lines.append(f"| {i} | {row['resume']} | {row['score_run1']} | {row['score_run2']} | {'Yes' if ok else 'No'} | {', '.join(row['missing_skills']) or '-'} |")
    lines.append("")
lines.append(f"Consistency: {same} of {total} pairs gave the same score in both runs.")

open("ranking.md", "w", encoding="utf-8").write("\n".join(lines))
json.dump(results, open("match_results.json", "w", encoding="utf-8"), indent=2, ensure_ascii=False)
print("\n" + "\n".join(lines))
