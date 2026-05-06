// src/App.jsx — SkillMatch 2.0 main app

import { useState } from "react";
import "./App.css";

import Features from "./Features";
import KnowMore from "./KnowMore";
import Auth     from "./pages/Auth";
import Survey   from "./pages/Survey";
import Chatbot  from "./pages/Chatbot";
import Roadmap  from "./pages/Roadmap";
import Results from "./pages/Results";

function App() {

  // ── Navigation State ───────────────────────────────────────────────
  const [page, setPage] = useState("home");   // home | features | knowmore
  const [step, setStep] = useState("home");   // survey | results | chatbot | roadmap[cite: 2]

  // ── Data State ─────────────────────────────────────────────────────
  const [recs, setRecs] = useState(null);

  const [currentUser, setCurrentUser] = useState(() => {
    const u = localStorage.getItem("sm_user");
    try { return u ? JSON.parse(u) : null; } catch { return null; }
  });

  const [userId, setUserId] = useState(() => {
    const u = localStorage.getItem("sm_user");
    try { return u ? JSON.parse(u).user_id : null; } catch { return null; }
  });

  const [showAuth, setShowAuth] = useState(false);

  // ── Auth Handlers ──────────────────────────────────────────────────
  const handleLogin = (user) => {
    if (user && user.user_id) {
      localStorage.setItem("sm_user", JSON.stringify(user));
      setCurrentUser(user);
      setUserId(user.user_id);
      setShowAuth(false);
    } else {
      console.error("Login failed: User data missing user_id");
    }
  };

  const handleLogout = () => {
    localStorage.removeItem("sm_user");
    setCurrentUser(null);
    setUserId(null);
    setStep("home");
    setPage("home");
  };

  // ── Auth Guard ─────────────────────────────────────────────────────
  const requireLogin = () => {
    if (!userId) {
      setShowAuth(true);
      return false;
    }
    return true;
  };

  // ── Navigation Controller ──────────────────────────────────────────
  const goTo = (target) => {
    // Features that REQUIRE login
    if (["survey", "chatbot", "roadmap"].includes(target)) {
      if (!requireLogin()) return;
    }

    setStep(target);
    setPage("home");
  };

  // ── Feature Rendering ──────────────────────────────────────────────
  if (step === "survey") {
    return (
      <Survey
        setStep={setStep}
        setRecs={setRecs}
        userId={userId}
      />
    );
  }

  if (step === "results") {
    return (
      <Results
        recs={recs}
        setStep={setStep}
        userId={userId}
      />
    );
  }

  if (step === "chatbot") {
    return (
      <Chatbot
        setStep={setStep}
        userId={userId}
      />
    );
  }

  if (step === "roadmap") {
    return (
      <Roadmap
        setStep={setStep}
        userId={userId} 
      />
    );
  }

  if (page === "features") {
    return <Features setPage={setPage} setStep={setStep} goTo={goTo} />;
  }

  if (page === "knowmore") {
    return <KnowMore setPage={setPage} />;
  }

  // ── HOME ───
  return (
    <>
      {/* AUTH MODAL */}
      {showAuth && (
        <Auth
          onLogin={handleLogin}
          onClose={() => setShowAuth(false)}
        />
      )}

      {/* NAVBAR */}
      <div className="navbar">
        <div className="logo">SkillMatch</div>

        <div className="nav-links">
          <span onClick={() => { setStep("home"); setPage("home"); }}>
            Home
          </span>

          <span onClick={() => setPage("features")}>
            Features
          </span>

          <span onClick={() => setPage("knowmore")}>
            Know More
          </span>
        </div>

        <div className="user-area">
          {userId ? (
            <span className="user-greeting">
              Hi, {currentUser?.name || `User ${userId}`}
            </span>
          ) : (
            <span className="user-greeting">
            </span>
          )}
        </div>
      </div>

      {/* HERO */}
      <div className="app-container fade-in">
        <div className="hero">
          <h1>
            Your Career, <span>Our Guidance</span>
            <br />— Let's Build Together
          </h1>

          <p>
            Discover your ideal path with smart insights and personalised roadmaps
          </p>

          <div className="btn-group">
            <button onClick={() => setPage("features")}>
              Explore Features →
            </button>

            {/* Get Started button is removed once user is logged in */}
            {!userId && (
              <button onClick={() => setShowAuth(true)}>
                Get Started
              </button>
            )}
          </div>
        </div>

        {/* FIXED LOGOUT ICON (Bottom Left) */}
        {userId && (
          <div className="fixed-logout-container" onClick={handleLogout} title="Logout">
            <div className="logout-icon-circle">
              <svg 
                viewBox="0 0 24 24" 
                fill="none" 
                stroke="currentColor" 
                strokeWidth="2" 
                strokeLinecap="round" 
                strokeLinejoin="round"
              >
                <path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4" />
                <polyline points="16 17 21 12 16 7" />
                <line x1="21" y1="12" x2="9" y2="12" />
              </svg>
            </div>
            <span className="logout-tooltip">Logout</span>
          </div>
        )}
      </div>
    </>
  );
}

export default App;