import { useState } from "react";
import "./Features.css";

function Features({ setPage, setStep }) {

  const features = [
    { title: "Chatbot", desc: "AI career assistant", action: "chatbot" },
    { title: "Roadmap", desc: "Generate roadmap", action: "roadmap" },
    { title: "Survey", desc: "Find your role", action: "survey" }
  ];

  const [chatResponse, setChatResponse] = useState("");
  const [loading, setLoading] = useState(false);

  const [animate, setAnimate] = useState(false);
  const [index, setIndex] = useState(0);

  // ===== NAVIGATION =====
  const prev = () => {
    setIndex((index - 1 + features.length) % features.length);
  };

  const next = () => {
    setIndex((index + 1) % features.length);
  };

  // ===== CARD CLICK HANDLER =====
  const handleClick = async (action) => {
    setAnimate(true);

    if (action === "roadmap") {
      setTimeout(() => {
        // Updated to trigger the roadmap step in App.jsx[cite: 13]
        setStep("roadmap");
        setPage("home");
        setAnimate(false);
      }, 400);
    }

    else if (action === "survey") {
      setTimeout(() => {
        setStep("survey");
        setPage("home");
        setAnimate(false);
      }, 400);
    }

    else if (action === "chatbot") {
      setTimeout(() => {
        // Redirecting to your external HTML file as requested[cite: 13]
        setStep("chatbot");
        setPage("home");
        setAnimate(false);
      }, 400);
    }
  };

  return (
    <div className={`features-container ${animate ? "fade-out" : ""}`}>

      <h1 className="title">Explore Features</h1>

      <div className="slider">

        {/* LEFT BUTTON */}
        <button className="nav-btn left" onClick={prev}>‹‹</button>

        {/* CARDS */}
        <div className="cards">

          {features.map((f, i) => {

            let position = "hidden";

            if (i === index) position = "active";
            else if (i === (index - 1 + features.length) % features.length) position = "left";
            else if (i === (index + 1) % features.length) position = "right";

            return (
              <div
                key={i}
                className={`card ${position} ${f.action === "chatbot" ? "chatbot-card" : ""}`}
                onClick={() => handleClick(f.action)}
              >

                {["chatbot", "roadmap", "survey"].includes(f.action) ? (
                  <>
                    {/* ICON */}
                    <div className={`chatbot-icon-circle icon-${f.action}`}>
                      {f.action === "chatbot" && "✨"}
                      {f.action === "roadmap" && "🗺"}
                      {f.action === "survey" && "📝"}
                    </div>

                    {/* TITLE */}
                    <h2 className="chatbot-title">
                      {f.action === "chatbot" && "Solve your problem with elegance"}
                      {f.action === "roadmap" && "Build your career roadmap"}
                      {f.action === "survey" && "Discover your ideal role"}
                    </h2>

                    {/* DESCRIPTION */}
                    <p className="chatbot-desc">
                      {f.action === "chatbot" &&
                        "The ultimate AI companion to guide your career journey."}

                      {f.action === "roadmap" &&
                        "Generate a personalized roadmap based on your skills and goals."}

                      {f.action === "survey" &&
                        "Answer a few questions and find the best role for you."}
                    </p>

                  </>
                ) : (
                  <>
                    <h2 className="card-title">{f.title}</h2>
                    <p className="card-desc">{f.desc}</p>
                  </>
                )}

              </div>
            );
          })}

        </div>

        {/* RIGHT BUTTON */}
        <button className="nav-btn right" onClick={next}>››</button>

      </div>

      <button className="back-btn" onClick={() => setPage("home")}>
        ← Back
      </button>

    </div>
  );
}

export default Features;