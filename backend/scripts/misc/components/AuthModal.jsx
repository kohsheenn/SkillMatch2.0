import { useState } from "react";
import "./AuthModal.css";

const API = "http://127.0.0.1:8000";

export default function AuthModal({ isOpen, onClose, onAuthSuccess }) {
  const [mode, setMode] = useState("login"); // login | signup
  const [form, setForm] = useState({
    name: "",
    email: "",
    password: "",
  });
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  if (!isOpen) return null;

  const handleChange = (e) => {
    setForm({ ...form, [e.target.name]: e.target.value });
  };

  const switchMode = (m) => {
    setMode(m);
    setError("");
  };

  const handleSubmit = async () => {
    setError("");

    if (!form.email || !form.password || (mode === "signup" && !form.name)) {
      return setError("Please fill all fields");
    }

    if (mode === "signup" && form.password.length < 6) {
      return setError("Password must be at least 6 characters");
    }

    setLoading(true);

    try {
      const res = await fetch(
        `${API}/auth/${mode === "login" ? "login" : "signup"}`,
        {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(form),
        }
      );

      const data = await res.json();

      if (!res.ok) throw new Error(data.detail || "Auth failed");

      localStorage.setItem("token", data.token);
      onAuthSuccess(data.user);
      onClose();
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="auth-overlay">
      <div className="auth-box">
        <button className="close-btn" onClick={onClose}>✕</button>

        <h2>{mode === "login" ? "Welcome back" : "Create account"}</h2>

        <p className="switch-text">
          {mode === "login" ? (
            <>
              Don't have an account?{" "}
              <span onClick={() => switchMode("signup")}>Sign up</span>
            </>
          ) : (
            <>
              Already have an account?{" "}
              <span onClick={() => switchMode("login")}>Login</span>
            </>
          )}
        </p>

        {error && <div className="error">{error}</div>}

        {mode === "signup" && (
          <input
            name="name"
            placeholder="Full Name"
            onChange={handleChange}
          />
        )}

        <input
          name="email"
          type="email"
          placeholder="Email"
          onChange={handleChange}
        />

        <input
          name="password"
          type="password"
          placeholder="Password"
          onChange={handleChange}
          onKeyDown={(e) => e.key === "Enter" && handleSubmit()}
        />

        <button onClick={handleSubmit} disabled={loading}>
          {loading ? "Please wait..." : mode === "login" ? "Login" : "Sign Up"}
        </button>
      </div>
    </div>
  );
}