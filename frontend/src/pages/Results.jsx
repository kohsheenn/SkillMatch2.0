import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import "./Results.css";

export default function Results() {
  const [results, setResults] = useState(null);
  const navigate = useNavigate();

  useEffect(() => {
    const user = JSON.parse(localStorage.getItem("user"));

    fetch(`http://localhost:8000/recommend/${user.user_id}`)
      .then(res => res.json())
      .then(data => setResults(data.recommendations));
  }, []);

  if (!results) {
    return <div style={{ color: "#fff" }}>Analyzing your profile...</div>;
  }

  return (
    <div className="results-wrapper">
      <h1>Your Career Report 🚀</h1>

      <div className="report-grid">
        {results.map((r, idx) => (
          <div key={idx} className="report-card glass">

            <h2>{r.role}</h2>
            <p><strong>Track:</strong> {r.track}</p>
            <p><strong>Confidence:</strong> {(r.confidence * 100).toFixed(0)}%</p>

            <p style={{ marginTop: "10px" }}>{r.why}</p>

            <h4>Skill Gap</h4>
            <ul>
              {r.skill_gap.missing_skills.map((s, i) => (
                <li key={i}>{s}</li>
              ))}
            </ul>

            <h4>Technologies to Learn</h4>
            <ul>
              {r.skill_gap.missing_technologies.map((t, i) => (
                <li key={i}>{t}</li>
              ))}
            </ul>

            <h4>Next Steps</h4>
            <ul>
              {r.roadmap.map((step, i) => (
                <li key={i}>{step}</li>
              ))}
            </ul>

            <button
              className="generate-plan-btn"
              onClick={() => navigate("/roadmap")}
            >
              Generate Plan 🚀
            </button>

          </div>
        ))}
      </div>
    </div>
  );
}