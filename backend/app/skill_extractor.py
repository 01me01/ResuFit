import re
from .skill_data import SKILL_DICTIONARY

def extract_skills_from_text(text):
    text = text.lower()
    found = set()

    for skill in SKILL_DICTIONARY:
        pattern = rf"\b{re.escape(skill.lower())}\b"
        if re.search(pattern, text):
            found.add(skill)

    return sorted(list(found))


def get_skill_match(resume_text, jd_text):
    resume_skills = extract_skills_from_text(resume_text)
    jd_skills = extract_skills_from_text(jd_text)

    matched = sorted(set(resume_skills) & set(jd_skills))
    missing = sorted(set(jd_skills) - set(resume_skills))

    # Skill Match Percentage
    if len(jd_skills) == 0:
        match_score = 0
    else:
        match_score = round((len(matched) / len(jd_skills)) * 100, 2)

    return {
        "resume_skills": resume_skills,
        "jd_skills": jd_skills,
        "matched_skills": matched,
        "missing_skills": missing,
        "match_score": match_score
    }
