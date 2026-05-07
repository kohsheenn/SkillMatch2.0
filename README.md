# SkillMatch 2.0 — README.md

````markdown
# SkillMatch 2.0 🚀
### AI-Powered Career Recommendation & Skill Gap Analysis Platform

SkillMatch 2.0 is an intelligent career guidance platform that helps students and aspiring professionals discover suitable IT career paths, identify missing skills, and generate personalized learning roadmaps.

The system combines:
- TF-IDF + Cosine Similarity
- Logistic Regression & Random Forest models
- Reinforcement Learning using LinUCB
- Skill Gap Analysis
- Adaptive Learning Roadmaps
- Gemini-powered AI explanations & chatbot

The platform is designed using a modular full-stack architecture with a React frontend and a FastAPI backend.

---

# 📌 Features

## ✅ Career Recommendation Engine
- Personalized career recommendations based on survey responses
- Uses:
  - TF-IDF vectorization
  - Cosine similarity
  - Logistic Regression
  - Random Forest
  - Reinforcement Learning (LinUCB)

## ✅ Skill Gap Analysis
- Compares user skills with role requirements
- Identifies:
  - Missing technical skills
  - Missing technologies
  - Learning gaps

## ✅ Adaptive Learning Roadmap
- Generates structured learning phases
- Role-specific roadmap blueprints
- Interactive roadmap generation
- AI-enhanced roadmap enrichment using Gemini

## ✅ Reinforcement Learning Personalization
- Uses contextual bandit algorithm (LinUCB)
- Learns from:
  - Role selections
  - Roadmap generation
  - User interaction signals
- Improves future recommendations dynamically

## ✅ AI Chatbot
- Gemini-powered chatbot for:
  - Career guidance
  - Skill suggestions
  - Roadmap explanations
  - IT industry insights

## ✅ Dynamic IT Role Classification
- Automatically classifies IT roles into tracks:
  - Backend
  - Frontend
  - AI/ML
  - Data Science
  - Cybersecurity
  - Cloud/DevOps
  - Full Stack
  - Systems
  - Networking
  - Data Engineering

---

# 🧠 Core Technologies

## Backend
- FastAPI
- PostgreSQL
- SQLAlchemy
- Psycopg2
- Pydantic

## Machine Learning
- Scikit-learn
- TF-IDF Vectorization
- Cosine Similarity
- Logistic Regression
- Random Forest

## Reinforcement Learning
- LinUCB Contextual Bandit

## AI Integration
- Google Gemini API

## Frontend
- React
- Vite
- Tailwind CSS
- ReactFlow

---

# 🏗️ System Architecture

The backend follows a modular architecture:

```text
Survey Input
    ↓
Profile Processing
    ↓
TF-IDF + Cosine Similarity
    ↓
ML Classifiers (LR + RF)
    ↓
LinUCB RL Re-ranking
    ↓
Skill Gap Analysis
    ↓
Adaptive Roadmap Generation
    ↓
Gemini AI Enrichment
````

---

# 📂 Project Structure

```text
backend/
│
├── main.py
├── db.py
├── requirements.txt
│
├── scripts/
│   ├── recommendation_engine.py
│   ├── roadmap.py
│   ├── explanation.py
│   ├── skill_gap.py
│   ├── submit_survey.py
│   ├── scoring_engine.py
│   ├── survey.py
│   ├── survey_mapper.py
│   ├── dynamic_layer.py
│   │
│   ├── algorithms/
│   │   ├── linucb.py
│   │   └── context_builder.py
│   │
│   ├── ml/
│   │   ├── tfidf_matcher.py
│   │   ├── logistic_classifier.py
│   │   └── random_forest_classifier.py
│   │
│   └── services/
│       ├── rl_service.py
│       └── chat_wrapper.py
```

---

# ⚙️ Installation

## 1. Clone Repository

```bash
git clone <repo-url>
cd skillmatch/backend
```

---

## 2. Create Virtual Environment

```bash
python -m venv SM
```

Activate environment:

### Windows

```bash
SM\Scripts\activate
```

### Linux / Mac

```bash
source SM/bin/activate
```

---

## 3. Install Dependencies

```bash
pip install -r requirements.txt
```

---

# 🔐 Environment Variables

Create a `.env` file inside backend/:

```env
DATABASE_URL=your_postgresql_url

GEMINI_API_KEY=your_gemini_api_key
GEMINI_API_KEY2=your_backup_key

GEMINI_MODEL=gemini-2.5-pro
```

---

# 🗄️ Database Setup

Ensure PostgreSQL is running.

Create required tables:

* users
* survey_questions
* survey_options
* user_responses
* skills
* technologies
* roles
* role_skills
* role_technologies
* user_roadmap
* dynamic_it_roles

Then seed survey data:

```bash
python scripts/survey.py
```

---

# ▶️ Running the Backend

```bash
python scripts/start.py
```

Backend runs on:

```text
http://127.0.0.1:8000
```

Swagger Docs:

```text
http://127.0.0.1:8000/docs
```

---

# 📡 API Endpoints

## Authentication

| Method | Endpoint       |
| ------ | -------------- |
| POST   | `/auth/signup` |
| POST   | `/auth/login`  |

## Survey

| Method | Endpoint         |
| ------ | ---------------- |
| GET    | `/survey`        |
| POST   | `/submit-survey` |

## Recommendations

| Method | Endpoint               |
| ------ | ---------------------- |
| GET    | `/recommend/{user_id}` |

## Roadmap

| Method | Endpoint                      |
| ------ | ----------------------------- |
| POST   | `/roadmap/generate/{user_id}` |
| GET    | `/roadmap/{user_id}`          |
| POST   | `/roadmap/{user_id}/complete` |

## Chatbot

| Method | Endpoint |
| ------ | -------- |
| POST   | `/chat`  |

## Utility

| Method | Endpoint       |
| ------ | -------------- |
| GET    | `/roles-list`  |
| GET    | `/skills-list` |
| GET    | `/health`      |

---

# 🧮 Machine Learning Pipeline

## TF-IDF + Cosine Similarity

Used to match user profiles with career role profiles.

Implemented in:

```text
tfidf_matcher.py
```

---

## Logistic Regression

Predicts role suitability probability.

Implemented in:

```text
logistic_classifier.py
```

---

## Random Forest

Provides ensemble-based role prediction.

Implemented in:

```text
random_forest_classifier.py
```

---

# 🎯 Reinforcement Learning (LinUCB)

The recommendation system uses the LinUCB contextual bandit algorithm.

Features used in context vector:

* Skill similarity score
* Technology similarity score
* Role track encoding

Tracks:

* backend
* frontend
* fullstack
* ai_ml
* data_science
* cloud_devops
* cybersecurity
* systems
* networking
* data_engineering

The RL model:

* Updates dynamically after user interactions
* Balances exploration and exploitation
* Personalizes recommendations over time

---

# 🛣️ Roadmap Generation

Roadmaps are generated using:

* Role-specific blueprints
* Skill dependency ordering
* AI enrichment using Gemini

Each roadmap contains:

* Learning phases
* Technologies
* Projects
* Interview preparation
* Suggested durations

---

# 💬 AI Chatbot

The chatbot:

* Uses Gemini API
* Maintains conversation history
* Provides:

  * Career advice
  * Roadmap explanations
  * Learning suggestions
  * Industry guidance

---

# 📊 Research Foundations

This project is inspired by:

* Contextual Bandit Recommendation Systems
* TF-IDF based Job Recommendation
* O*NET & ESCO Occupational Frameworks
* Adaptive Personalized Learning Systems

---

# 👨‍💻 Team Members

| Name            | Contribution                                  |
| --------------- | --------------------------------------------- |
| Kohsheen Razdan | UI/UX Design, Survey Research                 |
| Manayav Vatsal  | Backend Development, API Integration          |
| Avni Rastogi    | RL Backend, Recommendation Engine Integration |

---

# 📚 References

* LinUCB Contextual Bandits
* ESCO Occupational Dataset
* O*NET Occupational Framework
* Scikit-learn Documentation
* FastAPI Documentation
* Google Gemini API

---

# 🚀 Future Enhancements

* Live job market integration
* GitHub/LeetCode integration
* Real-time skill tracking
* Adaptive quizzes
* Gamified learning
* Mentor matching
* Predictive career trend analysis

---

# 📄 Project Report

Detailed project documentation and methodology are available in the project report.

---

# 🏁 Conclusion

SkillMatch 2.0 combines AI, Machine Learning, Reinforcement Learning, and graph-based learning systems to provide intelligent, personalized, and adaptive career guidance for students and aspiring IT professionals.

```

This README is based on your uploaded backend implementation files and project report. :contentReference[oaicite:0]{index=0} :contentReference[oaicite:1]{index=1}
```
