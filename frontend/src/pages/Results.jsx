import { useEffect, useState } from "react";
import html2canvas from "html2canvas";
import { jsPDF } from "jspdf";
import "./Results.css";

export default function Results({ setStep, setPage }) {

  const [results, setResults] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [selectedIndex, setSelectedIndex] = useState(0);

  useEffect(() => {

    const loadRecommendations = async () => {

      try {

        const rawUser =
          localStorage.getItem("sm_user") ||
          localStorage.getItem("user");

        if (!rawUser) {
          throw new Error("No user session found");
        }

        const user = JSON.parse(rawUser);

        const userId =
          user?.user_id ||
          user?.id ||
          user?.userId;

        if (!userId) {
          throw new Error("Invalid user object");
        }

        console.log("Fetching recommendations for:", userId);

        const response = await fetch(
          `http://localhost:8000/recommend/${userId}`
        );

        if (!response.ok) {
          throw new Error(
            `Backend error: ${response.status}`
          );
        }

        const data = await response.json();

        console.log("Recommendation response:", data);

        const recommendations =
          data?.recommendations ||
          [];

        setResults(recommendations);

      } catch (err) {

        console.error("RESULTS ERROR:", err);

        setError(err.message);

      } finally {

        setLoading(false);

      }
    };

    loadRecommendations();

  }, []);

  // -----------------------------------
  // LOADING
  // -----------------------------------

  if (loading) {
    return (
      <div
        style={{
          minHeight: "100vh",
          display: "flex",
          justifyContent: "center",
          alignItems: "center",
          color: "white",
          fontSize: "1.5rem",
        }}
      >
        Analyzing your profile...
      </div>
    );
  }

  // -----------------------------------
  // ERROR
  // -----------------------------------

  if (error) {
    return (
      <div
        style={{
          minHeight: "100vh",
          display: "flex",
          flexDirection: "column",
          justifyContent: "center",
          alignItems: "center",
          color: "white",
          gap: "12px",
        }}
      >
        <h2>Recommendation Engine Failed</h2>

        <p>{error}</p>
      </div>
    );
  }

  // -----------------------------------
  // EMPTY
  // -----------------------------------

  if (!results.length) {
    return (
      <div
        style={{
          minHeight: "100vh",
          display: "flex",
          justifyContent: "center",
          alignItems: "center",
          color: "white",
          fontSize: "1.5rem",
        }}
      >
        No recommendations generated.
      </div>
    );
  }

  // -----------------------------------
  // SUCCESS
  // -----------------------------------

  return (
    <div className="results-wrapper">

      {/* BACK BUTTON */}
      <button
        className="back-features-btn"
        onClick={() => {
          if (setPage) {
            setPage("features");
          } else {
            window.location.href = "/";
          }
        }}
      >
        ← Back to Features
      </button>

      <h1>Your Career Report 🚀</h1>

      <div className="report-grid">

        {results.map((r, idx) => (

          <div
            key={idx}
            className={`report-card glass ${selectedIndex === idx ? 'selected' : ''}`}
            onClick={() => setSelectedIndex(idx)}
          >

            <h2>{r?.role || "Unknown Role"}</h2>

            <p>
              <strong>Track:</strong>{" "}
              {r?.track || "N/A"}
            </p>

            <p>
              <strong>Confidence:</strong>{" "}
              {r?.confidence
                ? `${(r.confidence * 100).toFixed(0)}%`
                : "N/A"}
            </p>

            <p style={{ marginTop: "10px" }}>
              {r?.why || "No explanation available."}
            </p>

            <h4>Skill Gap</h4>

            <ul>
              {(r?.skill_gap?.missing_skills || []).map((s, i) => (
                <li key={i}>{s}</li>
              ))}
            </ul>

            <h4>Technologies to Learn</h4>

            <ul>
              {(r?.skill_gap?.missing_technologies || []).map((t, i) => (
                <li key={i}>{t}</li>
              ))}
            </ul>

            <h4>Next Steps</h4>

            <ul>
              {(r?.roadmap || []).map((step, i) => (
                <li key={i}>{step}</li>
              ))}
            </ul>

            {/* card actions can be added here if needed; clicking selects the card */}

          </div>

        ))}

      </div>

  {/* GLOBAL ACTIONS: single Generate Roadmap + Download PDF */}
      <div className="results-actions">

        <button
          className="roadmap-main-btn"
          onClick={() => {
            const r = results[selectedIndex];
            if (!r) return;

            try {
              localStorage.setItem("selected_role", JSON.stringify(r));
            } catch (e) { console.warn(e); }

            if (setStep) setStep("roadmap");
            else window.location.href = "/roadmap";
          }}
        >
          Generate Roadmap 🚀
        </button>

        <button
          className="download-pdf-btn"
          onClick={async () => {
            // render the visible results area to PDF
            const el = document.querySelector('.report-grid');
            if (!el) return;
            const clone = el.cloneNode(true);
            clone.style.background = getComputedStyle(document.body).background || '#0a1628';
            clone.style.padding = '24px';
            document.body.appendChild(clone);
            try {
              const canvas = await html2canvas(clone, { scale: 2, useCORS: true });
              const imgData = canvas.toDataURL('image/png');
              const pdf = new jsPDF('p', 'mm', 'a4');
              const imgProps = pdf.getImageProperties(imgData);
              const pdfWidth = pdf.internal.pageSize.getWidth();
              const pdfHeight = (imgProps.height * pdfWidth) / imgProps.width;
              pdf.addImage(imgData, 'PNG', 0, 0, pdfWidth, pdfHeight);
              pdf.save('recommendations.pdf');
            } catch (e) {
              console.error('PDF export failed', e);
            } finally {
              document.body.removeChild(clone);
            }
          }}
        >
          Download PDF
        </button>

      </div>

    </div>
  );
}