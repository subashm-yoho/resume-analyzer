from typing import List, Optional

from pydantic import BaseModel, Field, ValidationError


class ResumeData(BaseModel):
    candidate_name: Optional[str] = None
    skills: List[str] = Field(min_length=1)  # skills list must not be empty
    years_of_experience: Optional[float] = Field(default=None, ge=0, le=50)  # 0 to 50
    education: List[str] = []
    strengths: List[str] = []
    gaps: List[str] = []


if __name__ == "__main__":
    good = '{"candidate_name": "Arun", "skills": ["Python"], "years_of_experience": 3, "education": [], "strengths": [], "gaps": []}'
    bad_years = '{"candidate_name": "Rahul", "skills": ["Python"], "years_of_experience": 60, "education": [], "strengths": [], "gaps": []}'
    bad_skills = '{"candidate_name": "Test", "skills": [], "years_of_experience": 2, "education": [], "strengths": [], "gaps": []}'

    for label, raw in [("good", good), ("bad_years", bad_years), ("bad_skills", bad_skills)]:
        try:
            ResumeData.model_validate_json(raw)
            print(f"{label}: valid")
        except ValidationError as e:
            print(f"{label}: validation error -> {e.errors()[0]['msg']}")
