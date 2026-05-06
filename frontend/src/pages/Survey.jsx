import { useEffect, useState } from "react";
import "./Survey.css";

export default function Survey({ goTo }) {
  const [questions, setQuestions] = useState([]);
  const [answers, setAnswers] = useState({});
  const [current, setCurrent] = useState(0);
  const [error, setError] = useState(null);
  const [submitting, setSubmitting] = useState(false);

  useEffect(() => {
    fetch("http://localhost:8000/survey")
      .then(res => {
        if (!res.ok) throw new Error(`Server error: ${res.status}`);
        return res.json();
      })
      .then(data => {
        if (!data || data.length === 0) throw new Error("No questions returned from server.");
        setQuestions(data);
      })
      .catch(err => {
        console.error("Survey fetch failed:", err);
        setError(err.message);
      });
  }, []);

  // ── Guard: nothing loaded yet ──────
  if (error) {
    return (
      <div className="survey-card glass" style={{ textAlign: "center" }}>
        <p style={{ color: "#f87171", fontSize: "1.1rem" }}>⚠️ Could not load survey</p>
        <p style={{ opacity: 0.6, marginTop: 8 }}>{error}</p>
        <p style={{ opacity: 0.5, marginTop: 4, fontSize: "0.85rem" }}>
          Make sure your backend is running at <code>http://localhost:8000</code>
        </p>
        {goTo && (
          <button
            onClick={() => goTo("features")}
            style={{ marginTop: 24, padding: "10px 24px", borderRadius: 10,
              background: "rgba(255,255,255,0.1)", border: "1px solid rgba(255,255,255,0.2)",
              color: "#fff", cursor: "pointer" }}
          >
            ← Back
          </button>
        )}
      </div>
    );
  }

  if (questions.length === 0) {
    return (
      <div className="survey-card glass" style={{ textAlign: "center" }}>
        <div style={{ fontSize: "2rem", marginBottom: 12 }}>⏳</div>
        <p style={{ opacity: 0.7 }}>Loading survey questions…</p>
      </div>
    );
  }

  const q = questions[current] || {
  id: -1,
  question: "",
  options: [],
};

  // ── Handlers ───────────────
  const handleOptionToggle = (questionId, optionId) => {
    setAnswers(prev => {
      const existing = prev[questionId] || [];
      return {
        ...prev,
        [questionId]: existing.includes(optionId)
          ? existing.filter(id => id !== optionId)
          : [...existing, optionId],
      };
    });
  };

  const handleScale = (questionId, value) => {
    setAnswers(prev => ({ ...prev, [questionId]: [value] }));
  };

  const next = () => { if (current < questions.length - 1) setCurrent(c => c + 1); };
  const prev = () => { if (current > 0) setCurrent(c => c - 1); };

  const handleSubmit = async () => {
    // Try every key your login flow might use
    let user = null;
  for (const key of ["sm_user", "user", "currentUser", "auth", "session"]) {
      const raw = localStorage.getItem(key);
      if (raw) { try { user = JSON.parse(raw); break; } catch {} }
    }

    // Support nested shapes: { user: { user_id } } or flat { user_id }
    const inner = user?.user ?? user;
    const user_id = inner?.user_id ?? inner?.id ?? inner?.userId ?? inner?.uid;

    if (!user_id) {
      // Debug: show what's actually in localStorage
      const keys = Object.keys(localStorage);
      console.warn("localStorage keys:", keys);
      console.warn("localStorage dump:", keys.map(k => `${k}: ${localStorage.getItem(k)}`).join("\n"));
      alert(`Session not found. localStorage has: [${keys.join(", ")}] — check console for details.`);
      return;
    }

    setSubmitting(true);
    try {
      const option_ids = Object.values(answers)
      .flat()
      .filter(id => typeof id === "number" && id > 100);
      const res = await fetch("http://localhost:8000/submit-survey", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ user_id, option_ids }),
      });
      if (!res.ok) throw new Error(`Submit failed: ${res.status}`);

      // Navigate — works with both react-router and prop-based routing
      const recRes = await fetch(
  `http://localhost:8000/recommend/${user_id}`
);

const recData = await recRes.json();

console.log("Recommendations:", recData);

if (setRecs) {
  setRecs(recData.recommendations || []);
}

if (goTo) {
  goTo("results");
} else {
  window.location.href = "/results";
}
    } catch (err) {
      alert("Submission failed: " + err.message);
    } finally {
      setSubmitting(false);
    }
  };

  const isAnswered = Boolean(answers[q.id] && answers[q.id].length > 0);
  const isLast = current === questions.length - 1;
  const progress = ((current + 1) / questions.length) * 100;

  // ── Render ─────────────────
  return (
    <div className="survey-card glass">

      {/* Back to features */}
      <button
        onClick={() => goTo ? goTo("features") : (window.location.href = "/")}
        style={{
          background: "none", border: "none", color: "rgba(255,255,255,0.45)",
          cursor: "pointer", fontSize: "0.85rem", padding: 0, marginBottom: 16,
          display: "flex", alignItems: "center", gap: 6
        }}
      >
        ← Back to Features
      </button>

      {/* Progress bar */}
      <div style={{
        height: 4, borderRadius: 99, background: "rgba(255,255,255,0.1)",
        marginBottom: 32, overflow: "hidden"
      }}>
        <div style={{
          height: "100%", width: `${progress}%`, borderRadius: 99,
          background: "linear-gradient(90deg, #6366f1, #a855f7)",
          transition: "width 0.4s ease"
        }} />
      </div>

      <h2 style={{ marginBottom: 24, fontSize: "1.25rem", lineHeight: 1.5 }}>
        {q.question}
      </h2>

      {/* SCALE QUESTION */}
      {(q.options || []).length === 0 ? (
        <div className="scale-container">
          <div className="scale-buttons-row">
            {[1, 2, 3, 4, 5].map(val => (
              <button
                key={val}
                className={`glass-scale-btn ${answers[q.id]?.includes(val) ? "active" : ""}`}
                onClick={() => handleScale(q.id, val)}
              >
                {val}
              </button>
            ))}
          </div>
          <div className="scale-labels">
            <span>Low</span>
            <span>High</span>
          </div>
        </div>
      ) : (
        /* MULTI-SELECT OPTIONS */
        <div style={{ display: "flex", flexDirection: "column", gap: 10, margin: "8px 0 24px" }}>
          {q.options.map(opt => {
            const selected = answers[q.id]?.includes(opt.id);
            return (
              <label key={opt.id} style={{
                display: "flex", alignItems: "center", gap: 12,
                padding: "12px 16px", borderRadius: 12, cursor: "pointer",
                background: selected ? "rgba(99,102,241,0.25)" : "rgba(255,255,255,0.05)",
                border: selected ? "1px solid rgba(99,102,241,0.6)" : "1px solid rgba(255,255,255,0.1)",
                transition: "all 0.2s ease",
              }}>
                <input
                  type="checkbox"
                  style={{ display: "none" }}
                  checked={selected || false}
                  onChange={() => handleOptionToggle(q.id, opt.id)}
                />
                <span style={{
                  width: 18, height: 18, borderRadius: 5, flexShrink: 0,
                  border: selected ? "none" : "2px solid rgba(255,255,255,0.3)",
                  background: selected ? "linear-gradient(135deg,#6366f1,#a855f7)" : "transparent",
                  display: "flex", alignItems: "center", justifyContent: "center",
                  fontSize: 11
                }}>
                  {selected && "✓"}
                </span>
                {opt.label}
              </label>
            );
          })}
        </div>
      )}

      {/* NAV BUTTONS */}
      <div style={{ display: "flex", gap: 12, marginTop: 20 }}>
        <button
          onClick={prev}
          disabled={current === 0}
          style={{
            flex: 1, padding: "12px", borderRadius: 10,
            background: "rgba(255,255,255,0.07)", border: "1px solid rgba(255,255,255,0.15)",
            color: "#fff", cursor: current === 0 ? "not-allowed" : "pointer",
            opacity: current === 0 ? 0.4 : 1, transition: "all 0.2s"
          }}
        >
          ← Back
        </button>

        {isLast ? (
          <button
            onClick={handleSubmit}
            disabled={!isAnswered || submitting}
            style={{
              flex: 2, padding: "12px", borderRadius: 10,
              background: isAnswered && !submitting
                ? "linear-gradient(135deg,#6366f1,#a855f7)"
                : "rgba(255,255,255,0.07)",
              border: "none", color: "#fff", fontWeight: "bold",
              cursor: isAnswered && !submitting ? "pointer" : "not-allowed",
              opacity: isAnswered && !submitting ? 1 : 0.5, transition: "all 0.2s"
            }}
          >
            {submitting ? "Submitting…" : "Submit 🚀"}
          </button>
        ) : (
          <button
            onClick={next}
            disabled={!isAnswered}
            style={{
              flex: 2, padding: "12px", borderRadius: 10,
              background: isAnswered
                ? "linear-gradient(135deg,#6366f1,#a855f7)"
                : "rgba(255,255,255,0.07)",
              border: "none", color: "#fff", fontWeight: "bold",
              cursor: isAnswered ? "pointer" : "not-allowed",
              opacity: isAnswered ? 1 : 0.5, transition: "all 0.2s"
            }}
          >
            Next →
          </button>
        )}
      </div>

      <p style={{ marginTop: 16, opacity: 0.45, fontSize: "0.8rem", textAlign: "center" }}>
        Question {current + 1} of {questions.length}
      </p>
    </div>
  );
}