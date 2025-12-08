# main.py
from fastapi import FastAPI, File, UploadFile, Form
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from typing import Optional
from .resume_parser import find_sections, merge_uppercase_headings, auto_fix_headers
from .utils import extract_text_from_pdf_bytes, clean_text
import re
from .skill_extractor import get_skill_match
from .semantic_matcher import get_semantic_report
from dotenv import load_dotenv
load_dotenv()



app = FastAPI(title="ATS Checker - Text Extractor")

# Allow CORS from local frontend (adjust in production)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # React dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# def auto_fix_headers(text):
#     for hlist in SECTION_HEADERS.values():
#         for h in hlist:
#             pattern = re.compile(rf"({h})", flags=re.I)
#             text = pattern.sub(r"\n\1\n", text)
#     return text


@app.post("/extract-text")
async def extract_text(
    resume_file: UploadFile = File(...),
    jd_file: Optional[UploadFile] = File(None),
    jd_text: Optional[str] = Form(None)
):
    print(">>> REQUEST RECEIVED")    # <-- ADD THIS

    try:
        print(">>> Reading resume file...")
        resume_bytes = await resume_file.read()
        print(">>> Resume size:", len(resume_bytes))

        print(">>> Extracting text...")
        resume_raw = extract_text_from_pdf_bytes(resume_bytes)
        print(">>> Raw extracted length:", len(resume_raw))

        print(">>> Cleaning text...")
        resume_clean = clean_text(resume_raw)
        print(">>> Cleaned length:", len(resume_clean))

        print(">>> Merging uppercase headings...")
        resume_clean = merge_uppercase_headings(resume_clean)

        print(">>> Fixing headers...")
        resume_clean = auto_fix_headers(resume_clean)

        print(">>> Parsing sections...")
        parsed_sections = find_sections(resume_clean)

        print(">>> READY TO RETURN")   # <-- Key signal

        # -------------------------------
        # 6. JD extraction
        # -------------------------------
        if jd_text and jd_text.strip():
            jd_clean_final = clean_text(jd_text)
        elif jd_file:
            jd_bytes = await jd_file.read()
            jd_raw = extract_text_from_pdf_bytes(jd_bytes)
            jd_clean_final = clean_text(jd_raw)
        else:
            jd_clean_final = ""

        return {
            "resume_text": resume_clean,
            "jd_text": jd_clean_final,
            "parsed_resume": parsed_sections
        }

    except Exception as e:
        return JSONResponse({"error": str(e)}, status_code=500)

@app.post("/parse-resume")
async def parse_resume(resume_text: str = Form(...)):
    """
    Accept raw extracted resume text and split into ATS-friendly sections.
    """
    try:
        sections = find_sections(resume_text)
        return {
            "parsed_sections": sections
        }
    except Exception as e:
        return JSONResponse({"error": str(e)}, status_code=500)
    
@app.post("/skills-match")
async def skills_match(resume_text: str = Form(...), jd_text: str = Form(...)):
    try:
        result = get_skill_match(resume_text, jd_text)
        return result
    except Exception as e:
        return {"error": str(e)}
    

@app.post("/semantic-match")
async def semantic_match(
    resume_text: str = Form(...),
    jd_text: str = Form(...),
    parsed_resume: str = Form(...)
):
    """
    Computes section-wise and overall similarity between resume and JD.
    parsed_resume is a JSON string (from frontend)
    """
    import json
    try:
        parsed = json.loads(parsed_resume)
        result = get_semantic_report(parsed, jd_text, resume_text)
        return result
    except Exception as e:
        return {"error": str(e)}

from .llm_suggester_groq import generate_groq_suggestions
@app.post("/llm-suggestions")
async def llm_suggestions(
    resume_text: str = Form(...),
    jd_text: str = Form(...),
    skill_data: str = Form(...),
    semantic_data: str = Form(...),
    parsed_resume: str = Form(...)
):
    import json

    try:
        skill_dict = json.loads(skill_data)
        semantic_dict = json.loads(semantic_data)
        parsed_dict = json.loads(parsed_resume)

        suggestions = generate_groq_suggestions(
            resume_text, jd_text, skill_dict, semantic_dict, parsed_dict
        )

        return {"suggestions": suggestions}

    except Exception as e:
        return {"error": str(e)}
