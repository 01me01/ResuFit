from sentence_transformers import SentenceTransformer, util
import torch

# Load the model once (fast)
model = SentenceTransformer("all-MiniLM-L6-v2")

def compute_similarity(text1: str, text2: str) -> float:
    if not text1.strip() or not text2.strip():
        return 0.0

    emb1 = model.encode(text1, convert_to_tensor=True)
    emb2 = model.encode(text2, convert_to_tensor=True)

    sim = util.cos_sim(emb1, emb2).item()
    return round((sim + 1) / 2 * 100, 2)   # Convert cosine -1→1 into 0→100 range


def get_semantic_report(parsed_resume: dict, jd_text: str, resume_full: str):
    summary = parsed_resume.get("summary", "")
    experience = parsed_resume.get("experience", "")
    skills = parsed_resume.get("skills", "")

    return {
        "summary_similarity": compute_similarity(summary, jd_text),
        "experience_similarity": compute_similarity(experience, jd_text),
        "skills_similarity": compute_similarity(skills, jd_text),
        "overall_similarity": compute_similarity(resume_full, jd_text)
    }
