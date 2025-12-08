import React, { useState } from "react";
import { useNavigate } from "react-router-dom";
import axios from "axios";
import "./LandingPage.css";

export default function LandingPage() {
  const navigate = useNavigate();

  const [resumeFile, setResumeFile] = useState(null);
  const [jdFile, setJdFile] = useState(null);
  const [jdText, setJdText] = useState("");
  const [loading, setLoading] = useState(false);

  const handleExtractAndAnalyze = async (e) => {
    e.preventDefault();
    if (!resumeFile) return alert("Please upload a resume PDF");

    const form = new FormData();
    form.append("resume_file", resumeFile);
    if (jdFile) form.append("jd_file", jdFile);
    if (jdText.trim()) form.append("jd_text", jdText);

    try {
      setLoading(true);

      // 1️⃣ Extract Resume/JD Text + Parsed Resume
      const extractRes = await axios.post("http://localhost:8000/extract-text", form);

      const resumeText = extractRes.data.resume_text;
      const parsedResume = extractRes.data.parsed_resume;
      const finalJD = extractRes.data.jd_text;

      // 2️⃣ Skill Match
      const skillForm = new FormData();
      skillForm.append("resume_text", resumeText);
      skillForm.append("jd_text", finalJD);

      const skillRes = await axios.post("http://localhost:8000/skills-match", skillForm);

      // 3️⃣ Semantic Match
      const semanticForm = new FormData();
      semanticForm.append("resume_text", resumeText);
      semanticForm.append("jd_text", finalJD);
      semanticForm.append("parsed_resume", JSON.stringify(parsedResume));

      const semanticRes = await axios.post("http://localhost:8000/semantic-match", semanticForm);

      // 4️⃣ Navigate → Results Page WITH NECESSARY VALUES
      navigate("/results", {
        state: {
          parsed_resume: parsedResume,
          skill_match: skillRes.data,
          semantic_match: semanticRes.data,
          resume_text: resumeText,
          jd_text: finalJD,
          resume_file: URL.createObjectURL(resumeFile),
        },
      });

    } catch (err) {
      console.error(err);
      alert("Error analyzing resume");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="landing">

      {/* HERO SECTION */}
      <section className="hero-section">
        <div className="hero-left">
          <h1>ATS Resume Checker</h1>
          <p>Upload your resume and see how well it matches the job description using AI-powered scoring.</p>
        </div>

        <div className="hero-upload-card">
          <h3>Upload & Analyze Resume</h3>

          <form onSubmit={handleExtractAndAnalyze}>
            {/* Resume Upload */}
            <label className="file-label">
              <input
                type="file"
                accept="application/pdf"
                onChange={(e) => setResumeFile(e.target.files[0])}
              />
              <span className="file-btn">Upload Resume PDF</span>
              {resumeFile && <span className="file-name">{resumeFile.name}</span>}
            </label>

            {/* JD Upload */}
            <label className="file-label small">
              <input
                type="file"
                accept="application/pdf"
                onChange={(e) => setJdFile(e.target.files[0])}
              />
              <span className="file-btn small">Upload JD PDF</span>
              {jdFile && <span className="file-name">{jdFile.name}</span>}
            </label>

            {/* JD Text */}
            <textarea
              placeholder="Or paste job description here..."
              value={jdText}
              onChange={(e) => setJdText(e.target.value)}
            />

            <button type="submit" className="hero-submit-btn" disabled={loading}>
              {loading ? "Analyzing..." : "Extract & Analyze"}
            </button>
          </form>
        </div>
      </section>


      {/* WHY ATS MATTERS SECTION */}
      <section className="info-section">
        <h2>Why ATS Matters</h2>
        <p className="info-subtext">
          Most companies today use Applicant Tracking Systems to filter resumes.
          If your resume doesn’t match the job keywords, it may be rejected automatically.
        </p>

        <div className="info-grid">
          <div className="info-card">
            <h3>Keyword Filtering</h3>
            <p>ATS compares your resume keywords with the job description.</p>
          </div>

          <div className="info-card">
            <h3>Experience Mapping</h3>
            <p>ATS checks whether your experience aligns with the role.</p>
          </div>

          <div className="info-card">
            <h3>Resume Ranking</h3>
            <p>Your resume gets a score determining how well it fits the job.</p>
          </div>
        </div>
      </section>


      {/* HOW IT WORKS SECTION */}
      <section className="how-section">
        <h2>How It Works</h2>

        <div className="how-grid">
          <div className="how-step">
            <div className="how-number">1</div>
            <h3>Upload Resume</h3>
            <p>Upload your resume and job description.</p>
          </div>

          <div className="how-step">
            <div className="how-number">2</div>
            <h3>ATS Analysis</h3>
            <p>Our system checks skills match & semantic relevance.</p>
          </div>

          <div className="how-step">
            <div className="how-number">3</div>
            <h3>View ATS Score</h3>
            <p>See your score instantly and optimize your resume.</p>
          </div>
        </div>
      </section>

    </div>
  );
}
