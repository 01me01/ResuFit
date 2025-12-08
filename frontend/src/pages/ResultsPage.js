import React, { useState } from "react";
import { useLocation, useNavigate } from "react-router-dom";
import ScorePie from "../components/ScorePie";
import "./ResultPage.css";
import axios from "axios";

export default function ResultsPage() {
  const navigate = useNavigate();
  const location = useLocation();

  const parsedResume = location.state?.parsed_resume;
  const skillMatch = location.state?.skill_match;
  const semanticMatch = location.state?.semantic_match;
  const resumeText = location.state?.resume_text;
  const jdText = location.state?.jd_text;
  const resumeUrl = location.state?.resume_file;

  const [aiLoading, setAiLoading] = useState(false);
  const [aiSuggestions, setAiSuggestions] = useState(null);

  const generateAISuggestions = async () => {
    setAiLoading(true);

    try {
      const form = new FormData();
      form.append("resume_text", resumeText || "");
      form.append("jd_text", jdText || "");
      form.append("skill_data", JSON.stringify(skillMatch));
      form.append("semantic_data", JSON.stringify(semanticMatch));
      form.append("parsed_resume", JSON.stringify(parsedResume));

      const res = await axios.post("http://localhost:8000/llm-suggestions", form);
      setAiSuggestions(res.data.suggestions);
    } catch (err) {
      console.error(err);
      alert("AI suggestion generation failed");
    }

    setAiLoading(false);
  };

  if (!parsedResume || !skillMatch || !semanticMatch) {
    return (
      <div className="error-screen">
        <h2>No data found</h2>
        <button onClick={() => navigate("/")}>Back Home</button>
      </div>
    );
  }

  const overallScore = Math.round(
    (skillMatch.match_score * 0.6) +
    (semanticMatch.overall_similarity * 0.4)
  );

  return (
    <div className="results-page">

      {/* LEFT SECTION */}
      <div className="results-left">
        
        <div className="card score-card">
          <h2>Your ATS Score</h2>

          <div className="score-pies">
            <ScorePie value={skillMatch.match_score} label="Skill Match" />
            <ScorePie value={semanticMatch.overall_similarity} label="Semantic Match" />
            <ScorePie value={overallScore} label="Overall Score" />
          </div>

          {/* Missing Skills */}
          <div className="results-section">
            <h3>Missing Skills</h3>
            <ul>
              {skillMatch.missing_skills.length ? (
                skillMatch.missing_skills.map((s, i) => <li key={i}>⚠ {s}</li>)
              ) : (
                <p>No missing skills</p>
              )}
            </ul>
          </div>

          {/* Semantic Score Breakdown */}
          <div className="results-section">
            <h3>Semantic Breakdown</h3>
            <p>Summary Match: {semanticMatch.summary_similarity}%</p>
            <p>Experience Match: {semanticMatch.experience_similarity}%</p>
            <p>Skills Relevance: {semanticMatch.skills_similarity}%</p>
            <p><b>Overall:</b> {semanticMatch.overall_similarity}%</p>
          </div>

          {/* AI Button */}
          <button className="ai-btn" onClick={generateAISuggestions} disabled={aiLoading}>
            {aiLoading ? "Generating..." : "Generate AI Suggestions"}
          </button>

          {/* AI Output */}
          {aiSuggestions && (
  <div className="ai-output card">
    <h3>AI-Based Resume Improvement Suggestions</h3>

    {/* Summary Improvement */}
    <div className="ai-section">
      <h4>📝 Improved Summary</h4>
      <p>{aiSuggestions.summary_fix}</p>
    </div>

    {/* Experience Enhancements */}
    <div className="ai-section">
      <h4>💼 Experience Enhancements</h4>
      {aiSuggestions.experience_points.map((exp, index) => (
        <div key={index} className="exp-card">
          <p className="exp-title">{exp.job_title} — {exp.company}</p>
          <p className="exp-dates">{exp.dates}</p>
          <ul>
            {exp.bullet_points.map((point, i) => (
              <li key={i}> {point}</li>
            ))}
          </ul>
        </div>
      ))}
    </div>

    {/* Missing Skills Suggestions */}
    <div className="ai-section">
      <h4>⚠ Missing Skill Recommendations</h4>
      <ul>
        {aiSuggestions.missing_skill_lines.map((line, index) => (
          <li key={index}> {line}</li>
        ))}
      </ul>
    </div>

    {/* General Advice */}
    <div className="ai-section">
      <h4>💡 Overall Advice</h4>
      <ul>
        {aiSuggestions.overall_advice.map((advice, index) => (
          <li key={index}> {advice}</li>
        ))}
      </ul>
    </div>
  </div>
)}

        </div>

        {/* FAQ */}
        <div className="faq card">
          <h2>ATS FAQ</h2>

          <details>
            <summary>What is Semantic Similarity?</summary>
            <p>
              It measures how closely your resume's meaning aligns with the job description.
            </p>
          </details>

          <details>
            <summary>What is Skill Match?</summary>
            <p>
              Compares resume skills with JD skills and finds missing keywords.
            </p>
          </details>

          <details>
            <summary>What is Overall ATS Score?</summary>
            <p>
              A weighted blend of skills (60%) and semantic relevance (40%).
            </p>
          </details>

        </div>

      </div>

      {/* RIGHT SECTION */}
      <div className="results-right">
        <div className="card resume-viewer">
          <h2>Resume Preview</h2>

          {resumeUrl ? (
            <object data={resumeUrl} type="application/pdf" className="resume-preview-frame">
              <p>PDF cannot be displayed.</p>
            </object>
          ) : (
            <p>No PDF available</p>
          )}
        </div>
      </div>
    </div>
  );
}
