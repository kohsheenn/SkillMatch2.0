import { useState, useEffect, useRef } from "react";
import "./Chatbot.css";
import { sendChatMessage } from "../api/api";

function Chatbot({ setStep, userId }) {
  const [messages, setMessages] = useState([]);
  const [userInput, setUserInput] = useState("");
  const [loading, setLoading] = useState(false);
  const scrollRef = useRef(null);

  const suggestions = [
    "Business Analyst skills",
    "Match my skills",
    "Career transitions",
    "Data Scientist info"
  ];

  useEffect(() => {
    // Exact greeting from your image
    setMessages([
      {
        role: "bot",
        text: `👋 Hi! I'm your **SkillMatch Assistant** — powered by Gemini AI and an ESCO database of 3,043 occupations.\n\nI can help you with:\n• **Role → Skills**: "What skills do I need for a Business Analyst role?"\n• **Skills → Roles**: "I know Python, SQL, and Power BI — what roles suit me?"\n• **Career transitions**: "I'm a BA, what roles can I move to?"\n• **General questions**: Anything else you'd like to know!\n\nTry one of the suggestions below, or type your own question.`
      },
    ]);
  }, []);

  useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
    }
  }, [messages, loading]);

  const handleSend = async (text = userInput) => {
    const trimmed = text.trim();
    if (!trimmed || loading) return;

    const newMsgs = [...messages, { role: "user", text: trimmed }];
    setMessages(newMsgs);
    setUserInput("");
    setLoading(true);

    // Build history from current messages (exclude the greeting, only real exchanges)
    const history = messages
      .filter(m => m.role === "user" || m.role === "bot")
      .map(m => ({ role: m.role === "bot" ? "assistant" : "user", text: m.text }));

    try {
      const res = await sendChatMessage(trimmed, history);
      setMessages([...newMsgs, { role: "bot", text: res.reply }]);
    } catch (err) {
      setMessages([...newMsgs, { role: "bot", text: "⚠️ Error connecting to AI." }]);
    } finally {
      setLoading(false);
    }
  };

  const renderText = (text) => {
    return text.split("\n").map((line, i) => {
      const formatted = line
        .replace(/\*\*(.*?)\*\*/g, "<b>$1</b>")
        .replace(/^•\s(.*)/, "• $1");
      return <span key={i} dangerouslySetInnerHTML={{ __html: formatted + "<br/>" }} />;
    });
  };

  return (
    <div className="cb-wrapper">
      <div className="cb-container">
        {/* Header */}
        <div className="cb-header">
          <div className="cb-home-btn" onClick={() => setStep("home")}>
            <div className="cb-home-icon">Home</div>
          </div>
          <div className="cb-header-info">
            <h2>SkillMatch Assistant</h2>
            <p>Career & Skills Intelligence</p>
          </div>
        </div>

        {/* Chat Body */}
        <div className="cb-body" ref={scrollRef}>
          {messages.map((m, i) => (
            <div key={i} className={`cb-msg-row ${m.role}`}>
              <div className="cb-avatar">{m.role === "bot" ? "SM" : "You"}</div>
              <div className="cb-bubble">{renderText(m.text)}</div>
            </div>
          ))}
          {loading && (
            <div className="cb-msg-row bot">
              <div className="cb-avatar">SM</div>
              <div className="cb-bubble">
                <div className="cb-typing"><span></span><span></span><span></span></div>
              </div>
            </div>
          )}
        </div>

        {/* Footer with Suggestions and Input */}
        <div className="cb-footer">
          <div className="cb-suggestions">
            {suggestions.map((s, i) => (
              <button key={i} onClick={() => handleSend(s)}>{s}</button>
            ))}
          </div>
          <div className="cb-input-area">
            <input
              value={userInput}
              onChange={(e) => setUserInput(e.target.value)}
              onKeyDown={(e) => e.key === "Enter" && handleSend()}
              placeholder="Ask about roles, skills, or careers..."
            />
            <button className="cb-send-btn" onClick={() => handleSend()}>
              Send ↗
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}

export default Chatbot;