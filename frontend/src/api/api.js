const BASE = "http://localhost:8000";

async function handle(res) {
  const data = await res.json();
  if (!res.ok) throw new Error(data.detail || data.error || "Request failed");
  return data;
}

// ── AUTH ───────
export const signup = (name, email, password) =>
  fetch(`${BASE}/auth/signup`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ name, email, password }),
  }).then(handle);

export const login = (email, password) =>
  fetch(`${BASE}/auth/login`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email, password }),
  }).then(handle);

// ── SURVEY ─────
export const getSurvey = () =>
  fetch(`${BASE}/survey`).then(handle);

export const submitSurvey = (user_id, option_ids) =>
  fetch(`${BASE}/submit-survey`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ user_id, option_ids }),
  }).then(handle);

// ── RECOMMEND ──
export const getRecommendations = (user_id) =>
  fetch(`${BASE}/recommend/${user_id}`).then(handle);

// ── DATA LISTS (for Roadmap form) ─────────────────────────────────────────────
export const getRolesList = () =>
  fetch(`${BASE}/roles-list`).then(handle);

export const getSkillsList = () =>
  fetch(`${BASE}/skills-list`).then(handle);

// ── ROADMAP ────
export const generateRoadmap = (user_id, role_id, skill_ids = [], custom_skills = []) =>
  fetch(`${BASE}/roadmap/generate/${user_id}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ role_id, skill_ids, custom_skills }),
  }).then(handle);

export const getRoadmap = (user_id) =>
  fetch(`${BASE}/roadmap/${user_id}`).then(handle);

export const completeTask = (user_id, task) =>
  fetch(`${BASE}/roadmap/${user_id}/complete`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ task }),
  }).then(handle);

// ── CHAT ───────
export const chat = (user_id, message) =>
  fetch(`${BASE}/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ user_id, message }),
  }).then(handle);

export const sendChatMessage = (message, history = []) =>
  fetch(`${BASE}/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ message, history }),
  }).then(handle);