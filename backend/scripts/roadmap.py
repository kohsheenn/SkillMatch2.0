import os
import json
import re

from pathlib import Path
from dotenv import load_dotenv
from google import genai

from db import get_connection

# ── ENV ───────────────────────────────────────────────────────────────────────

env_path = Path(__file__).parent / ".env"
load_dotenv(dotenv_path=env_path)

api_key = os.getenv("GEMINI_API_KEY2") or os.getenv("GEMINI_API_KEY")
client  = genai.Client(api_key=api_key)


# ══════════════════════════════════════════════════════════════════════════════
# ROLE BLUEPRINTS  — deterministic skeleton, never changes
# ══════════════════════════════════════════════════════════════════════════════

ROLE_BLUEPRINTS = {

    "backend": {
        "Phase 1: Foundations": [
            "Python programming",
            "Object-Oriented Programming",
            "Data Structures & Algorithms",
            "SQL and database fundamentals"
        ],
        "Phase 2: Backend Development": [
            "FastAPI or Express.js",
            "REST API development",
            "Authentication with JWT",
            "PostgreSQL integration"
        ],
        "Phase 3: Scalable Systems": [
            "Redis caching",
            "Docker containers",
            "Microservices architecture",
            "API security and testing"
        ],
        "Phase 4: Portfolio Projects": [
            "Build scalable backend system",
            "Deploy production-grade API",
            "Implement CI/CD pipeline"
        ],
        "Phase 5: Interview Preparation": [
            "Backend interview questions",
            "System design fundamentals",
            "Database optimization"
        ]
    },

    "frontend": {
        "Phase 1: Foundations": [
            "HTML5 & CSS3 fundamentals",
            "JavaScript ES6+",
            "DOM manipulation",
            "Responsive design principles"
        ],
        "Phase 2: Frontend Frameworks": [
            "React fundamentals and hooks",
            "State management with Redux",
            "TypeScript basics",
            "Component architecture"
        ],
        "Phase 3: Advanced Frontend": [
            "Next.js and SSR/SSG",
            "Tailwind CSS",
            "Performance optimization",
            "Accessibility and testing"
        ],
        "Phase 4: Portfolio Projects": [
            "Build a full SPA with React",
            "Deploy with Vercel/Netlify",
            "Build a component library"
        ],
        "Phase 5: Interview Preparation": [
            "JavaScript interview questions",
            "React patterns and best practices",
            "Frontend system design"
        ]
    },

    "fullstack": {
        "Phase 1: Foundations": [
            "JavaScript/TypeScript fundamentals",
            "HTML5 & CSS3",
            "SQL and NoSQL databases",
            "Git and version control"
        ],
        "Phase 2: Frontend": [
            "React and component design",
            "State management",
            "REST API consumption",
            "Responsive UI with Tailwind"
        ],
        "Phase 3: Backend": [
            "Node.js and Express.js",
            "REST API development",
            "Authentication and authorization",
            "PostgreSQL and MongoDB"
        ],
        "Phase 4: Portfolio Projects": [
            "Build full-stack CRUD application",
            "Integrate third-party APIs",
            "Deploy full-stack app on cloud"
        ],
        "Phase 5: Interview Preparation": [
            "Full-stack interview questions",
            "System design for web apps",
            "Code review and refactoring"
        ]
    },

    "data_science": {
        "Phase 1: Foundations": [
            "Python programming",
            "NumPy fundamentals",
            "Pandas data analysis",
            "Statistics for data science"
        ],
        "Phase 2: Data Analysis": [
            "Exploratory Data Analysis",
            "Data visualization with Matplotlib/Seaborn",
            "SQL for analytics",
            "Feature engineering"
        ],
        "Phase 3: Machine Learning": [
            "Scikit-learn",
            "Classification and regression models",
            "Model evaluation and cross-validation",
            "Hyperparameter tuning"
        ],
        "Phase 4: Advanced AI": [
            "Deep Learning fundamentals",
            "Neural networks with TensorFlow/PyTorch",
            "NLP basics",
            "Model deployment with FastAPI"
        ],
        "Phase 5: Portfolio & Interviews": [
            "End-to-end ML project on real dataset",
            "Kaggle competition workflow",
            "ML interview preparation"
        ]
    },

    "ai_ml": {
        "Phase 1: Foundations": [
            "Python and OOP",
            "Linear algebra and calculus for ML",
            "NumPy and Pandas",
            "Probability and statistics"
        ],
        "Phase 2: Classical ML": [
            "Scikit-learn pipelines",
            "Supervised and unsupervised learning",
            "Feature selection and engineering",
            "Model evaluation metrics"
        ],
        "Phase 3: Deep Learning": [
            "Neural networks from scratch",
            "PyTorch fundamentals",
            "CNNs for computer vision",
            "RNNs and LSTMs for sequences"
        ],
        "Phase 4: Advanced Topics": [
            "Transformer architecture",
            "HuggingFace for NLP",
            "Reinforcement learning basics",
            "MLOps and experiment tracking"
        ],
        "Phase 5: Portfolio & Interviews": [
            "Build and deploy an ML model",
            "Contribute to open-source ML project",
            "ML system design interviews"
        ]
    },

    "cloud_devops": {
        "Phase 1: Foundations": [
            "Linux fundamentals",
            "Bash scripting",
            "Networking basics (TCP/IP, DNS, HTTP)",
            "Git and version control"
        ],
        "Phase 2: Containerization": [
            "Docker fundamentals",
            "Docker Compose",
            "Kubernetes basics",
            "Container registries"
        ],
        "Phase 3: Cloud Platforms": [
            "AWS core services (EC2, S3, RDS, Lambda)",
            "IAM and security groups",
            "Terraform for infrastructure as code",
            "Cloud cost management"
        ],
        "Phase 4: CI/CD & Monitoring": [
            "GitHub Actions pipelines",
            "Jenkins basics",
            "Prometheus and Grafana",
            "Log aggregation with ELK stack"
        ],
        "Phase 5: Interview Preparation": [
            "DevOps interview questions",
            "Cloud architecture design",
            "SRE principles and SLOs"
        ]
    },

    "cybersecurity": {
        "Phase 1: Foundations": [
            "Networking fundamentals (OSI model, TCP/IP)",
            "Linux administration",
            "Cryptography basics",
            "Security frameworks (CIA triad)"
        ],
        "Phase 2: Offensive Security": [
            "Ethical hacking methodology",
            "Reconnaissance and OSINT",
            "Web application vulnerabilities (OWASP Top 10)",
            "Burp Suite for web testing"
        ],
        "Phase 3: Defensive Security": [
            "SIEM tools and log analysis",
            "Intrusion detection systems",
            "Incident response workflow",
            "Wireshark for traffic analysis"
        ],
        "Phase 4: Specialization": [
            "Penetration testing with Metasploit",
            "CTF challenges and write-ups",
            "Cloud security fundamentals",
            "Malware analysis basics"
        ],
        "Phase 5: Certifications & Interviews": [
            "CompTIA Security+ preparation",
            "CEH or OSCP roadmap",
            "Security interview questions"
        ]
    },

    "data_engineering": {
        "Phase 1: Foundations": [
            "Python programming",
            "SQL advanced queries",
            "Data modelling (star schema, snowflake)",
            "Linux and shell scripting"
        ],
        "Phase 2: Data Pipelines": [
            "Apache Airflow for orchestration",
            "ETL pipeline design",
            "Kafka for streaming data",
            "Data quality and validation"
        ],
        "Phase 3: Big Data & Cloud": [
            "Apache Spark fundamentals",
            "AWS Redshift or BigQuery",
            "Data lake architecture",
            "dbt for transformations"
        ],
        "Phase 4: Portfolio Projects": [
            "Build end-to-end ETL pipeline",
            "Real-time streaming dashboard",
            "Cloud data warehouse project"
        ],
        "Phase 5: Interview Preparation": [
            "Data engineering interview questions",
            "System design for data systems",
            "SQL optimization challenges"
        ]
    },

    "systems": {
        "Phase 1: Foundations": [
            "C/C++ fundamentals",
            "Memory management and pointers",
            "Operating system concepts",
            "Computer architecture basics"
        ],
        "Phase 2: Systems Programming": [
            "Linux system calls",
            "Concurrency and multithreading",
            "Network programming with sockets",
            "File systems and I/O"
        ],
        "Phase 3: Performance & Safety": [
            "Profiling and optimization",
            "Rust for systems programming",
            "Debugging with GDB",
            "Security in systems code"
        ],
        "Phase 4: Portfolio Projects": [
            "Build a simple shell in C",
            "Implement a basic HTTP server",
            "Build a concurrent key-value store"
        ],
        "Phase 5: Interview Preparation": [
            "Systems design interview questions",
            "Low-level coding challenges",
            "OS and networking deep dives"
        ]
    }
}

# ── Phase → skill keyword mapping for injection ───────────────────────────────

SKILL_PHASE_MAP = {
    # foundations
    "python": "Phase 1",   "java": "Phase 1",      "sql": "Phase 1",
    "c": "Phase 1",        "c++": "Phase 1",        "javascript": "Phase 1",
    "typescript": "Phase 1", "statistics": "Phase 1", "numpy": "Phase 1",
    "pandas": "Phase 1",   "linux": "Phase 1",

    # core tools / frameworks
    "react": "Phase 2",    "fastapi": "Phase 2",    "django": "Phase 2",
    "flask": "Phase 2",    "express": "Phase 2",    "node": "Phase 2",
    "rest api": "Phase 2", "postgresql": "Phase 2", "mongodb": "Phase 2",
    "scikit": "Phase 3",   "sklearn": "Phase 3",    "matplotlib": "Phase 2",
    "seaborn": "Phase 2",

    # advanced
    "docker": "Phase 3",   "kubernetes": "Phase 3", "redis": "Phase 3",
    "kafka": "Phase 3",    "terraform": "Phase 3",  "aws": "Phase 3",
    "tensorflow": "Phase 4","pytorch": "Phase 4",   "huggingface": "Phase 4",
    "spark": "Phase 3",    "airflow": "Phase 2",    "dbt": "Phase 3",
    "jwt": "Phase 2",      "microservices": "Phase 3",

    # interview / portfolio
    "system design": "Phase 5", "dsa": "Phase 1", "algorithms": "Phase 1",
}


def inject_missing_skills(blueprint: dict, missing_skills: list) -> dict:
    """Add missing skills into the most appropriate phase of the blueprint."""
    enriched = {phase: list(tasks) for phase, tasks in blueprint.items()}

    for skill in missing_skills:
        skill_lower = skill.lower().strip()
        already_present = any(
            skill_lower in t.lower()
            for tasks in enriched.values()
            for t in tasks
        )
        if already_present:
            continue

        # Find target phase
        target_phase = None
        for keyword, phase_prefix in SKILL_PHASE_MAP.items():
            if keyword in skill_lower:
                # Find matching phase key
                for phase_key in enriched:
                    if phase_prefix in phase_key:
                        target_phase = phase_key
                        break
                if target_phase:
                    break

        # Default to Phase 2 if no match
        if not target_phase:
            for phase_key in enriched:
                if "Phase 2" in phase_key:
                    target_phase = phase_key
                    break

        if target_phase:
            enriched[target_phase].append(skill)

    return enriched


# ── JSON helpers ──────────────────────────────────────────────────────────────

def extract_json(text: str):
    text = text.strip()
    fence = re.search(r"```(?:json)?\s*([\s\S]*?)```", text)
    if fence:
        text = fence.group(1).strip()
    start, end = text.find("["), text.rfind("]")
    if start != -1 and end != -1:
        text = text[start:end + 1]
    return json.loads(text)


def normalise_roadmap(raw):
    if not isinstance(raw, list):
        raise ValueError("Roadmap must be a list")
    result = []
    for section in raw:
        topic = section.get("topic") or section.get("phase") or "Learning Phase"
        raw_tasks = section.get("tasks") or section.get("steps") or []
        tasks = []
        for t in raw_tasks:
            if isinstance(t, str):
                tasks.append({"task": t, "duration": "2 weeks"})
            else:
                title    = t.get("task") or t.get("title") or "Task"
                tools    = t.get("platforms") or t.get("tools") or ""
                project  = t.get("project_idea") or ""
                prep     = t.get("interview_prep") or ""
                enhanced = title
                if tools:
                    enhanced += f" (Tools: {tools})"
                tasks.append({
                    "task":     enhanced,
                    "duration": t.get("duration") or "2 weeks",
                    "project":  project,
                    "prep":     prep,
                })
        if tasks:
            result.append({"topic": topic, "tasks": tasks})
    return result


# ══════════════════════════════════════════════════════════════════════════════
# CORE GENERATION  — blueprint → inject → Gemini enrichment
# ══════════════════════════════════════════════════════════════════════════════

def generate_roadmap_llm(user_id, role, skill_gap):

    role_title     = role.get("title", "Software Engineer")
    track          = role.get("track", "fullstack").lower()

    missing_skills = skill_gap.get("missing_skills", [])
    missing_tech   = skill_gap.get("missing_technologies", [])
    all_missing    = list(set(missing_skills + missing_tech))

    # ── STEP 1: get blueprint ────────────────────────────────────────────────
    blueprint = ROLE_BLUEPRINTS.get(track) or ROLE_BLUEPRINTS.get("fullstack")

    # ── STEP 2: inject missing skills into correct phases ────────────────────
    enriched_blueprint = inject_missing_skills(blueprint, all_missing)

    # ── STEP 3: ask Gemini to enrich descriptions only ───────────────────────
    blueprint_json = json.dumps(
        [{"phase": p, "topics": t} for p, t in enriched_blueprint.items()],
        indent=2
    )

    prompt = f"""You are a Senior Technical Lead at a top tech company.

You have been given a FIXED roadmap structure for a {role_title}.
Your ONLY job is to enrich each topic with:
- A specific, actionable task description (1 sentence, mention real tools)
- A realistic duration
- A concrete project idea (optional but preferred)
- An interview prep tip (for Phase 5 only)

ROLE: {role_title}
TRACK: {track}

FIXED STRUCTURE TO ENRICH:
{blueprint_json}

RULES:
- DO NOT change the phase names or reorder phases
- DO NOT add or remove phases
- DO NOT add soft skills
- Every task description must mention a specific tool, library, or concept
- Keep descriptions concise and practical

OUTPUT FORMAT — return ONLY a JSON array:
[
  {{
    "topic": "Phase 1: Foundations",
    "tasks": [
      {{
        "task": "Specific enriched task description mentioning real tools",
        "platforms": "tool1, tool2",
        "project_idea": "brief project idea",
        "interview_prep": "interview tip (Phase 5 only)",
        "duration": "X weeks"
      }}
    ]
  }}
]

ONLY RETURN JSON. NO EXPLANATION."""

    try:
        response = client.models.generate_content(
            model="gemini-1.5-flash",
            contents=prompt
        )
        raw_text = response.text.strip()
        print("\n===== GEMINI ENRICHED ROADMAP =====")
        print(raw_text[:2000])
        print("===================================\n")

        match = re.search(r"\[\s*\{.*\}\s*\]", raw_text, re.DOTALL)
        if not match:
            raise ValueError("No JSON found in Gemini response")

        parsed  = json.loads(match.group(0))
        roadmap = normalise_roadmap(parsed)

        if not roadmap:
            raise ValueError("Empty roadmap after normalisation")

        return roadmap

    except Exception as e:
        print(f"\n⚠️  Gemini enrichment failed: {e} — using blueprint fallback")
        return blueprint_to_roadmap(enriched_blueprint)


def blueprint_to_roadmap(blueprint: dict) -> list:
    """Convert raw blueprint dict to roadmap format (no Gemini needed)."""
    roadmap = []
    durations = ["2 weeks", "2 weeks", "3 weeks", "4 weeks", "2 weeks"]
    for i, (phase, tasks) in enumerate(blueprint.items()):
        dur = durations[i] if i < len(durations) else "2 weeks"
        roadmap.append({
            "topic": phase,
            "tasks": [{"task": t, "duration": dur} for t in tasks]
        })
    return roadmap


# ── DB helpers ────────────────────────────────────────────────────────────────

def save_roadmap(user_id, role_id, roadmap):
    conn = get_connection()
    cur  = conn.cursor()
    cur.execute("DELETE FROM user_roadmap WHERE user_id = %s", (user_id,))
    for section in roadmap:
        for t in section["tasks"]:
            cur.execute("""
                INSERT INTO user_roadmap (user_id, role_id, topic, task, duration)
                VALUES (%s, %s, %s, %s, %s)
            """, (user_id, role_id, section["topic"], t["task"], t["duration"]))
    conn.commit()
    conn.close()


def generate_adaptive_roadmap(user_id, role, skill_gap, user_data=None):
    roadmap = generate_roadmap_llm(user_id, role, skill_gap)
    save_roadmap(user_id, role["role_id"], roadmap)
    return roadmap


def get_user_roadmap(user_id):
    conn = get_connection()
    cur  = conn.cursor()
    cur.execute("""
        SELECT topic, task, duration
        FROM user_roadmap
        WHERE user_id = %s
        ORDER BY topic
    """, (user_id,))
    rows = cur.fetchall()
    conn.close()
    result = {}
    for topic, task, duration in rows:
        if topic not in result:
            result[topic] = []
        result[topic].append({"task": task, "duration": duration})
    return result


def mark_task_done(user_id, task):
    conn = get_connection()
    cur  = conn.cursor()
    cur.execute("""
        UPDATE user_roadmap SET completed = TRUE
        WHERE user_id = %s AND task = %s
    """, (user_id, task))
    conn.commit()
    conn.close()
    return {"status": "success"}