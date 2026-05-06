import { useState, useEffect } from "react";
import { generateRoadmap, getRoadmap, completeTask, getRolesList, getSkillsList } from "../api/api";
import html2canvas from "html2canvas";
import { jsPDF } from "jspdf";
import "./Roadmap.css";

// ── Track → colour (mirrors context_builder.py TRACKS) ───
const TRACK_COLORS = {
  backend:          "#6366f1",
  frontend:         "#06b6d4",
  fullstack:        "#8b5cf6",
  data_engineering: "#f59e0b",
  data_science:     "#10b981",
  ai_ml:            "#ec4899",
  cloud_devops:     "#3b82f6",
  cybersecurity:    "#ef4444",
  networking:       "#f97316",
  systems:          "#84cc16",
};
const trackColor = t => TRACK_COLORS[t] || "#94a3b8";

// ── Phase icons 
const PHASE_ICONS = ["🧱", "⚙️", "🗄️", "🚀", "🧠", "🎯", "🔐", "📦"];

export default function Roadmap({ setStep, userId }) {

  // ── Form state 
  const [roles,          setRoles]          = useState([]);
  const [skills,         setSkills]         = useState([]);
  const [search,         setSearch]         = useState("");
  const [selectedRoleId, setSelectedRoleId] = useState("");
  const [selectedSkills, setSelectedSkills] = useState([]);
  const [customInput,    setCustomInput]    = useState("");
  const [customTech,     setCustomTech]     = useState([]);

  // ── Result state ─
  const [roadmapData, setRoadmapData] = useState(null);  // { topic: [tasks] }
  const [skillGap,    setSkillGap]    = useState(null);
  const [roleTitle,   setRoleTitle]   = useState("");
  const [roleTrack,   setRoleTrack]   = useState("");

  // ── UI state ─
  const [view,    setView]    = useState("form");
  const [loading, setLoading] = useState(false);
  const [error,   setError]   = useState("");

  // ── Load lists once 
  useEffect(() => {
    getRolesList()
      .then(setRoles)
      .catch(() => setRoles([
        { id: 20, title: "Software Developer" },
        { id: 25, title: "Blockchain Engineer" },
        { id: 28, title: "Data Scientist" },
      ]));

    getSkillsList()
      .then(setSkills)
      .catch(() => setSkills([
        { id: 22, name: "Programming" },
        { id: 17, name: "Problem Solving" },
        { id: 5,  name: "Mathematics" },
      ]));
  }, []);


  // If user clicked "Generate Roadmap" from Results, load that selection
  useEffect(() => {
    try {
      const saved = localStorage.getItem("selected_role");
      if (!saved) return;
      const roleData = JSON.parse(saved);

      // attempt to set the selected role fields
      if (roleData) {
        // Role in Results may be named `role` (string) or may contain an `id`/`occ_id`.
        // Try to find a matching role from loaded `roles` list; otherwise set selectedRoleId to empty
        const match = roles.find(r =>
          r.title?.toLowerCase() === (roleData.role || "").toLowerCase()
          || String(r.id) === String(roleData.id || roleData.occ_id || roleData.role_id || "")
        );

        if (match) {
          setSelectedRoleId(match.id);
        }

        setRoleTitle(roleData.role || match?.title || "");
        setRoleTrack(roleData.track || "");

        // Populate skills from the saved role's skill_gap
        setSkills(roleData.skill_gap?.missing_skills || []);

        // If a role title exists, auto-generate the roadmap for convenience
        // Note: we only auto-generate if roles list or selectedRoleId is available
        (async () => {
          try {
            if (roleData.id || roleData.occ_id || match) {
              const roleId = roleData.id || roleData.occ_id || match?.id || selectedRoleId;
              if (roleId) {
                setLoading(true);
                const result = await generateRoadmap(userId, roleId, roleData.skill_gap?.missing_skills || [], roleData.skill_gap?.missing_technologies || []);

                const grouped = {};
                (result.roadmap || []).forEach(section => {
                  grouped[section.topic] = section.tasks.map(t => ({
                    task:      t.task,
                    duration:  t.duration,
                    completed: false,
                  }));
                });

                setRoadmapData(grouped);
                setSkillGap(result.skill_gap || null);
                setRoleTitle(result.role || roleData.role || "");
                setRoleTrack(result.track || roleData.track || "");
                setView("roadmap");
              }
            }
          } catch (e) {
            console.warn("Auto-generate roadmap failed:", e);
          } finally {
            setLoading(false);
            // remove saved role to avoid repeated auto-generation
            try { localStorage.removeItem("selected_role"); } catch (e) {}
          }
        })();
      }
    } catch (e) {
      console.warn("Could not parse selected_role from localStorage:", e);
    }
  }, [roles]);

  // ── Helpers ──
  const toggleSkill = (id) =>
    setSelectedSkills(prev =>
      prev.includes(id) ? prev.filter(x => x !== id) : [...prev, id]
    );

  const addCustom = (e) => {
    if (e.key === "Enter" && customInput.trim()) {
      e.preventDefault();
      const val = customInput.trim();
      if (!customTech.includes(val)) setCustomTech(prev => [...prev, val]);
      setCustomInput("");
    }
  };

  const removeCustom = (val) =>
    setCustomTech(prev => prev.filter(s => s !== val));

  const filteredRoles = roles.filter(r =>
    r.title.toLowerCase().includes(search.toLowerCase())
  );

  // ── Generate ──
  const handleGenerate = async () => {
    if (!selectedRoleId) { setError("Please select a target role first."); return; }
    setError("");
    setLoading(true);
    try {
      // POST /roadmap/generate/{userId}
      // Returns { roadmap, role, track, skill_gap, rl_updated }
      const result = await generateRoadmap(userId, selectedRoleId, selectedSkills, customTech);

      // The backend now returns the roadmap directly as a list of { topic, tasks[] }
      // Convert to the { topic: tasks[] } shape the display uses
      const grouped = {};
      (result.roadmap || []).forEach(section => {
        grouped[section.topic] = section.tasks.map(t => ({
          task:      t.task,
          duration:  t.duration,
          completed: false,
        }));
      });

      setRoadmapData(grouped);
      setSkillGap(result.skill_gap || null);
      setRoleTitle(result.role    || "");
      setRoleTrack(result.track   || "");
      setView("roadmap");
    } catch (e) {
      setError("Generation failed: " + e.message);
    } finally {
      setLoading(false);
    }
  };

  const downloadPDF = async () => {
    const original = document.querySelector('.rm-wrapper');
    if (!original) return;

    // Clone and prepare an offscreen container to avoid CSS from the app interfering
    const clone = original.cloneNode(true);
    clone.style.width = original.scrollWidth + 'px';
    clone.style.position = 'fixed';
    clone.style.left = '-9999px';
    clone.style.top = '0';
    clone.style.background = getComputedStyle(original).background || '#0a1628';
    document.body.appendChild(clone);

    try {
      // Let the browser render the clone (fonts, images) before capture
      await new Promise(r => setTimeout(r, 240));
      clone.style.overflow = 'visible';
      const width = clone.scrollWidth;
      const height = clone.scrollHeight;

      // Capture full-size canvas
      const canvas = await html2canvas(clone, {
        scale: 2,
        useCORS: true,
        width,
        height,
        windowWidth: width,
        windowHeight: height,
      });

      // Slice the big canvas into A4-sized slices to avoid embedding one huge image
      const pdf = new jsPDF('p', 'mm', 'a4');
      const imgWidthMm = 210;
      const pageHeightMm = 297;

      // conversion: mm per pixel
      const mmPerPx = imgWidthMm / canvas.width;
      const pageHeightPx = Math.floor(pageHeightMm / mmPerPx);

      let y = 0;
      let pageIndex = 0;
      while (y < canvas.height) {
        const sliceHeightPx = Math.min(pageHeightPx, canvas.height - y);

        // create a temporary canvas for this slice
        const sliceCanvas = document.createElement('canvas');
        sliceCanvas.width = canvas.width;
        sliceCanvas.height = sliceHeightPx;
        const ctx = sliceCanvas.getContext('2d');
        ctx.fillStyle = getComputedStyle(clone).background || '#0a1628';
        ctx.fillRect(0, 0, sliceCanvas.width, sliceCanvas.height);
        ctx.drawImage(canvas, 0, y, canvas.width, sliceHeightPx, 0, 0, canvas.width, sliceHeightPx);

        const imgData = sliceCanvas.toDataURL('image/png');
        const imgHeightMm = sliceHeightPx * mmPerPx;

        if (pageIndex > 0) pdf.addPage();
        pdf.addImage(imgData, 'PNG', 0, 0, imgWidthMm, imgHeightMm);

        y += sliceHeightPx;
        pageIndex += 1;
      }

      pdf.save('roadmap.pdf');
    } finally {
      document.body.removeChild(clone);
    }
  };

  // ── Mark task complete 
  const handleToggleTask = async (topic, taskName) => {
    try {
      await completeTask(userId, taskName);
      // Optimistic update — flip completed locally
      setRoadmapData(prev => ({
        ...prev,
        [topic]: prev[topic].map(t =>
          t.task === taskName ? { ...t, completed: !t.completed } : t
        ),
      }));
    } catch (e) {
      console.error("Complete task failed:", e);
    }
  };

  // ── Progress calculation ─────
  const allTasks  = Object.values(roadmapData || {}).flat();
  const doneTasks = allTasks.filter(t => t.completed).length;
  const pct       = allTasks.length ? Math.round((doneTasks / allTasks.length) * 100) : 0;

  // LOADING
  if (loading) return (
    <div className="rm-loading-screen">
      <div className="rm-spinner" />
      <p className="rm-loading-title">Building Your Roadmap…</p>
      <p className="rm-loading-sub">
        Calculating skill gap → LinUCB updating your track → Gemini generating phases
      </p>
      <div className="rm-loading-steps">
        <div className="rm-step active">📊 Skill Gap Analysis</div>
        <div className="rm-step-arrow">→</div>
        <div className="rm-step active">🧠 LinUCB Ranking</div>
        <div className="rm-step-arrow">→</div>
        <div className="rm-step active">✨ AI Phase Generation</div>
      </div>
    </div>
  );

  // FORM VIEW
  if (view === "form") return (
    <div className="rm-wrapper">
      <button className="rm-back-btn" onClick={() => setStep("home")}>← Back</button>

      <div className="rm-form-card">
        <h1 className="rm-title">Find Your Dream Path</h1>

        {/* ── Step 1: Role ── */}
        <div className="rm-section">
          <div className="rm-step-label"><span className="rm-step-num">1</span> Target Occupation</div>
          <div className="rm-search-row">
            <input
              type="text"
              className="rm-input"
              placeholder="Search roles…"
              value={search}
              onChange={e => setSearch(e.target.value)}
            />
            <select
              className="rm-select"
              value={selectedRoleId}
              onChange={e => setSelectedRoleId(e.target.value)}
            >
              <option value="">— Choose a role —</option>
              {filteredRoles.map(r => (
                <option key={r.id} value={r.id}>{r.title}</option>
              ))}
            </select>
          </div>
          {selectedRoleId && (
            <div className="rm-selected-role">
              ✓ Selected: <strong>{roles.find(r => r.id == selectedRoleId)?.title}</strong>
            </div>
          )}
        </div>

        {/* ── Step 2: DB Skills ── */}
        <div className="rm-section">
          <div className="rm-step-label">
            <span className="rm-step-num">2</span>
            Your Current Skills
            <span className="rm-step-hint">{selectedSkills.length} selected</span>
          </div>
          <div className="rm-chip-grid">
            {skills.map(s => (
              <div
                key={s.id}
                className={`rm-chip ${selectedSkills.includes(s.id) ? "active" : ""}`}
                onClick={() => toggleSkill(s.id)}
              >
                {selectedSkills.includes(s.id) && <span className="rm-chip-check">✓ </span>}
                {s.name}
              </div>
            ))}
          </div>
        </div>

        {/* ── Step 3: Custom tech ── */}
        <div className="rm-section">
          <div className="rm-step-label">
            <span className="rm-step-num">3</span>
            Add Specific Technologies
            <span className="rm-step-hint">type &amp; press Enter</span>
          </div>
          <input
            type="text"
            className="rm-input"
            placeholder="e.g. React, Docker, FastAPI…"
            value={customInput}
            onChange={e => setCustomInput(e.target.value)}
            onKeyDown={addCustom}
          />
          {customTech.length > 0 && (
            <div className="rm-chip-grid" style={{ marginTop: 14 }}>
              {customTech.map(s => (
                <div key={s} className="rm-chip active rm-chip-custom">
                  {s}
                  <span className="rm-chip-remove" onClick={() => removeCustom(s)}>×</span>
                </div>
              ))}
            </div>
          )}
        </div>

        {error && <p className="rm-error">{error}</p>}

        <button className="rm-gen-btn" onClick={handleGenerate}>
          Generate My Roadmap →
        </button>
      </div>
    </div>
  );

  // ROADMAP VIEW
  const color = trackColor(roleTrack);

  return (
    <div className="rm-wrapper roadmap-view">
      <button className="rm-back-btn" onClick={() => setStep("home")}>← Back</button>

      {/* ── Header ── */}
      <div className="rm-roadmap-header">
        <div>
          <h2 className="rm-roadmap-title">Personalized Learning Path</h2>
          <div className="rm-roadmap-meta">
            {roleTitle && <span className="rm-role-tag">{roleTitle}</span>}
            {roleTrack && (
              <span
                className="rm-track-tag"
                style={{ background: color + "22", color, border: `1px solid ${color}44` }}
              >
                {roleTrack}
              </span>
            )}
          </div>
        </div>
        <div className="rm-header-actions">
          <button className="rm-action-btn" onClick={downloadPDF}>Download PDF</button>
          <button className="rm-action-btn" onClick={() => setView("form")}>Edit Skills</button>
        </div>
      </div>

      {/* ── LinUCB badge ── */}
      <div className="rl-badge" style={{ borderColor: color }}>
        <span className="rl-dot" style={{ background: color }} />
        <span>LinUCB updated · track preference recorded: <strong style={{ color }}>{roleTrack || "IT"}</strong></span>
      </div>

      {/* ── Overall progress bar ── */}
      <div className="rm-progress-block">
        <div className="rm-progress-top">
          <span>Overall Progress</span>
          <span>{doneTasks} / {allTasks.length} tasks · {pct}%</span>
        </div>
        <div className="rm-progress-track">
          <div
            className="rm-progress-fill"
            style={{ width: `${pct}%`, background: `linear-gradient(90deg, ${color}, #8b5cf6)` }}
          />
        </div>
      </div>

      {/* ── Skill gap chips ── */}
      {skillGap && (skillGap.missing_skills?.length > 0 || skillGap.missing_technologies?.length > 0) && (
        <div className="rm-gap-row">
          <span className="rm-gap-label">Gaps being addressed:</span>
          {skillGap.missing_skills?.map(s => (
            <span key={s} className="rm-gap-chip skill">{s}</span>
          ))}
          {skillGap.missing_technologies?.map(t => (
            <span key={t} className="rm-gap-chip tech">{t}</span>
          ))}
        </div>
      )}

      {/* SOFT SKILLS */}
      {skillGap?.soft_skills?.length > 0 && (
        <div className="rm-gap-row">
          <span className="rm-gap-label">Soft Skills</span>
          {skillGap.soft_skills.map((s, i) => (
            <span key={i} className="rm-gap-chip soft">{s}</span>
          ))}
        </div>
      )}

      {/* ── Phases ── */}
      <div className="rm-phases">
        {Object.entries(roadmapData || {}).map(([topic, tasks], phaseIdx) => {
          const phaseDone = tasks.filter(t => t.completed).length;
          const phaseTotal = tasks.length;
          const phasePct = phaseTotal ? Math.round((phaseDone / phaseTotal) * 100) : 0;

          return (
            <div key={topic} className="rm-phase">
              {/* Phase connector line (not on last) */}
              {phaseIdx < Object.keys(roadmapData).length - 1 && (
                <div className="rm-phase-connector" />
              )}

              {/* Phase header */}
              <div className="rm-phase-header">
                <span className="rm-phase-icon">{PHASE_ICONS[phaseIdx % PHASE_ICONS.length]}</span>
                <div>
                  <div className="rm-phase-title">{topic}</div>
                  <div className="rm-phase-progress-label">{phaseDone}/{phaseTotal} done · {phasePct}%</div>
                </div>
                <div className="rm-phase-bar-wrap">
                  <div className="rm-phase-bar">
                    <div
                      className="rm-phase-bar-fill"
                      style={{ width: `${phasePct}%`, background: color }}
                    />
                  </div>
                </div>
              </div>

              {/* Task bubbles */}
              <div className="rm-bubbles">
                {tasks.map((t, i) => (
                  <div
                    key={i}
                    className={`rm-bubble ${t.completed ? "done" : "pending"}`}
                    style={t.completed ? { borderColor: "#10b981" } : { borderColor: color }}
                    onClick={() => handleToggleTask(topic, t.task)}
                    title="Click to mark complete"
                  >
                    <div className="rm-bubble-status">
                      {t.completed
                        ? <span className="rm-bubble-check">✓</span>
                        : <span className="rm-bubble-num">{i + 1}</span>
                      }
                    </div>
                    <div className="rm-bubble-task">{t.task}</div>
                    <div className="rm-bubble-duration">{t.duration}</div>
                  </div>
                ))}
              </div>
            </div>
          );
        })}
      </div>

      {pct === 100 && (
        <div className="rm-completion-banner">
          🎉 Roadmap complete! You're ready for <strong>{roleTitle}</strong>.
        </div>
      )}
    </div>
  );
}