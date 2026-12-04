AI Resume Analyzer - Part 1 Submission
Branch: feature/resume-analyzer
Model: Gemini (gemini-3.5-flash-lite), JSON mode, temperature 0
Prompt version: prompt_v1.txt

Task 1 - Resume Input Handling
read_resume(path) extracts text with PyMuPDF (PDF) or plain reading (txt), cleans extra spaces, page numbers and repeated headers, and raises a clear error for empty or scanned PDFs. Tokens counted with tiktoken (approximate).

Scanned file output: scanned.pdf: Error - no text found (scanned file)

Task 2 - Schema
{
  "candidate_name": "string | null",
  "skills": ["string"],
  "years_of_experience": "number | null",
  "education": ["string"],
  "strengths": ["string"],
  "gaps": ["string"]
}
Task 2 - System Prompt (v1)
ROLE
You are an expert resume parser for a recruitment team.

TASK
Read the resume text given by the user and extract the candidate's details.

OUTPUT FORMAT
Return ONLY a valid JSON object with exactly these keys:

candidate_name: string or null
skills: list of strings
years_of_experience: number or null
education: list of strings (degree, institution, year)
strengths: list of strings
gaps: list of strings
No markdown, no explanation, no extra keys.
CONSTRAINTS

Never invent facts. Use only information present in the resume text.
If a single value is missing, use null. If a list has nothing, use an empty list [].
Do not guess years_of_experience. Calculate it only from dates or statements in the resume.
Do not include personal details such as phone number or address.
Keep each strength and gap under 15 words.
Manual Verification (3 resumes)
Resume	Errors	Details
resume_01.pdf	1	Strengths said "CI/CD"; resume only mentions CI (GitHub Actions), not CD
resume_04.pdf	0	All fields matched the resume
resume_07.txt (messy)	1	Resume has conflicting experience claims (15 years and 60 years); model returned 15 instead of null

Total: 2 errors across 3 resumes.

Learning
Skills extraction was accurate (no invented skills in the 3 checked resumes).
Errors came from over-claiming in strengths and from conflicting data. A prompt v2 can add: "If experience values conflict, use null and mention it in gaps."
Part 2 adds Pydantic validation (years 0-50) and retry to catch cases like this.
