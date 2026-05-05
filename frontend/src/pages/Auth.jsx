import { useState } from 'react';
import { signup, login } from "../api/api";
import "./Auth.css";

export default function Auth({ onLogin, onClose }) {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [name, setName] = useState('');
  const [mode, setMode] = useState('login');
  const [error, setError] = useState(null);
  const [isLoading, setIsLoading] = useState(false);

  const handleSubmit = async (e) => {
    if (e) e.preventDefault();
    setError(null);
    setIsLoading(true);

    try {
      let res;
      if (mode === 'signup') {
        if (!name) throw new Error("Please enter your name");
        res = await signup(name, email, password);
      } else {
        res = await login(email, password);
      }

      // Safe Check: Ensure res and res.user exist before proceeding
      if (!res || !res.user) {
        throw new Error("Invalid response from server. Please try again.");
      }

      // Store the token if it exists
      if (res.token) {
        localStorage.setItem('sm_token', res.token);
      }

      // Save user to localStorage
      localStorage.setItem('sm_user', JSON.stringify(res.user));
      
      // Pass the user object to the App.jsx handler
      onLogin(res.user);
      
      if (onClose) onClose();
      
    } catch (e) {
      console.error("Auth Error Detail:", e);
      // This displays the specific "user_id" error or any API error gracefully
      setError(e.message || 'Authentication failed');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="auth-overlay">
      <div className="auth-card fade-in">
        <button className="close-x" onClick={() => onClose && onClose()}>✕</button>
        
        <div className="auth-header">
          <h2>{mode === 'login' ? 'Welcome Back' : 'Join SkillMatch'}</h2>
          <p>{mode === 'login' ? 'Enter your details to continue' : 'Start your career journey today'}</p>
        </div>

        <form onSubmit={handleSubmit}>
          {mode === 'signup' && (
            <div className="input-box">
              <label>Full Name</label>
              <input 
                type="text"
                placeholder="Avni Rastogi"
                value={name} 
                onChange={e => setName(e.target.value)} 
                required
              />
            </div>
          )}

          <div className="input-box">
            <label>Email Address</label>
            <input 
              type="email" 
              placeholder="name@example.com"
              value={email} 
              onChange={e => setEmail(e.target.value)} 
              required
            />
          </div>

          <div className="input-box">
            <label>Password</label>
            <input 
              type="password" 
              placeholder="••••••••"
              value={password} 
              onChange={e => setPassword(e.target.value)} 
              required
            />
          </div>

          {error && <div className="error-msg">{error}</div>}

          <button type="submit" className="auth-btn-primary" disabled={isLoading}>
            {isLoading ? "Connecting..." : (mode === 'login' ? 'Sign In' : 'Create Account')}
          </button>
        </form>

        <div className="auth-switch">
          <span>{mode === 'login' ? "Don't have an account?" : "Already a member?"}</span>
          <button type="button" onClick={() => { setMode(mode === 'login' ? 'signup' : 'login'); setError(null); }}>
            {mode === 'login' ? 'Sign Up' : 'Log In'}
          </button>
        </div>
      </div>
    </div>
  );
}