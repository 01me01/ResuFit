import os
import json
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

# Initialize Groq client
client = Groq(api_key=os.getenv("GROQ_API_KEY"))


#########################################
# UTIL
#########################################

def tiny(text, max_chars=150):
    if not text:
        return ""
    text = text.replace("\n", " ").strip()
    return text[:max_chars] + "..." if len(text) > max_chars else text


#########################################
# PROMPT
#########################################

def build_prompt(summary, experience, missing, focus, weak):
    return f"""
Improve this resume based ONLY on job requirements.

SUMMARY: {summary}
EXPERIENCE: {experience}
MISSING_SKILLS: {', '.join(missing)}
JD_FOCUS: {focus}
WEAK_SECTIONS: {', '.join(weak)}

Return ONLY VALID JSON (no backticks, no text outside JSON):

{{
 "summary_fix": "",
 "experience_points": [],
 "missing_skill_lines": [],
 "overall_advice": []
}}
"""


#########################################
# MAIN FUNCTION
#########################################

def generate_groq_suggestions(resume_text, jd_text, skill_data, semantic_data, parsed_resume):

    # Very short extraction for LLaMA/Mixtral
    summary = tiny(parsed_resume.get("summary", ""))
    experience = tiny(parsed_resume.get("experience", ""))
    focus = tiny(jd_text)
    missing = skill_data.get("missing_skills", [])

    weak = []
    if semantic_data.get("summary_similarity", 100) < 50:
        weak.append("summary")
    if semantic_data.get("experience_similarity", 100) < 50:
        weak.append("experience")
    if semantic_data.get("skills_similarity", 100) < 50:
        weak.append("skills")

    prompt = build_prompt(summary, experience, missing, focus, weak)

    # Call Groq
    response = client.chat.completions.create(
    model="llama-3.1-8b-instant",
    messages=[{"role": "user", "content": prompt}],
    temperature=0.2,
    max_tokens=300
)


    text = response.choices[0].message.content

    # Try extract JSON
    try:
        start = text.find("{")
        end = text.rfind("}")
        if start != -1 and end != -1:
            return json.loads(text[start:end+1])
        return {"raw": text}
    except:
        return {"raw": text}
