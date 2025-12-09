# 🚀 ResuFit — AI-Powered ATS Resume Analyzer

ResuFit is a modern, AI-enhanced ATS Resume Checker that analyzes how well a candidate’s resume matches a job description.
It evaluates skill gaps, semantic similarity, ATS scores, and provides AI-generated improvement suggestions using Groq LLM.

ResuFit aims to help job seekers improve their chances of getting shortlisted by giving clear, actionable insights in seconds.

## 🌟 Features
#### ✅ Resume Text Extraction
Extracts text from PDF resumes using PyMuPDF (fitz).

#### ✅ Job Description Parsing
Extracts text from JD PDF or manual text input.

#### ✅ Resume Section Parsing
Smart classification into:

* Summary

* Skills

* Experience

* Projects

* Certifications

* Education

Uses heuristic detection + section cleanup.

#### ✅ Skill Match Analysis

Identifies:

Matched skills, Missing skills, Resume skills list, JD-required skills, Generates Skill Match Score.

#### ✅ Semantic Similarity

Computes:
Summary similarity, Experience similarity, Skills similarity, Overall semantic score, Uses Sentence Transformers.

#### ✅ AI Suggestions (Groq LLM)

#### ✅ Beautiful Frontend UI (React)

## 🧩 Tech Stack
### Frontend

- React.js

- React Router

- CSS3 (custom styling)

- react-minimal-pie-chart
 
### Backend

- FastAPI

- PyMuPDF (fitz)

- Sentence Transformers

- Groq API (LLaMA / Gemma LLM Models)

- Python 3.10+

### AI / NLP

- Skill extraction

- Embedding-based similarity
 
- LLM-powered resume enhancement


