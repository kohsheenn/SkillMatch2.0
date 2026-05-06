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
# ROLE-SPECIFIC BLUEPRINTS  (keyed by lowercase role title)
# Fallback: TRACK_BLUEPRINTS  (keyed by track)
# ══════════════════════════════════════════════════════════════════════════════

ROLE_BLUEPRINTS = {

    # ── DATA SCIENCE CLUSTER ─────────────────────────────────────────────────

    "data scientist": {
        "Phase 1: Python & Math Foundations": [
            "Python programming (NumPy, Pandas, Matplotlib)",
            "Statistics: probability, distributions, hypothesis testing",
            "Linear algebra and calculus for ML",
            "SQL for data extraction and analysis"
        ],
        "Phase 2: Machine Learning": [
            "Scikit-learn: regression, classification, clustering",
            "Feature engineering and selection",
            "Model evaluation: cross-validation, ROC, F1",
            "Hyperparameter tuning with GridSearchCV"
        ],
        "Phase 3: Advanced ML & Deep Learning": [
            "Deep learning with TensorFlow or PyTorch",
            "NLP: text preprocessing, TF-IDF, word embeddings",
            "Time series forecasting",
            "Ensemble methods: XGBoost, LightGBM"
        ],
        "Phase 4: Portfolio Projects": [
            "End-to-end ML project: EDA → model → deployment",
            "Kaggle competition: top 20% finish",
            "Build a recommendation system",
            "Deploy ML model as REST API with FastAPI"
        ],
        "Phase 5: Interview Preparation": [
            "ML interview questions: bias-variance, overfitting",
            "Statistics interview questions",
            "Case study: A/B testing and experimentation",
            "SQL interview challenges (window functions, CTEs)"
        ]
    },

    "data analyst": {
        "Phase 1: Data Foundations": [
            "SQL: joins, aggregations, window functions, CTEs",
            "Excel: pivot tables, VLOOKUP, data cleaning",
            "Python basics: Pandas and NumPy for data wrangling",
            "Statistics: mean, median, correlation, distributions"
        ],
        "Phase 2: Visualization & Reporting": [
            "Tableau or Power BI: dashboards and reports",
            "Matplotlib and Seaborn for Python charts",
            "Google Data Studio / Looker basics",
            "Storytelling with data principles"
        ],
        "Phase 3: Advanced Analytics": [
            "A/B testing and statistical significance",
            "Cohort analysis and funnel analysis",
            "Predictive analytics with Scikit-learn",
            "Python Pandas: advanced groupby, merge, reshape"
        ],
        "Phase 4: Portfolio Projects": [
            "End-to-end analysis report: real dataset + insights",
            "Interactive Tableau/Power BI dashboard",
            "SQL-driven business intelligence project",
            "Publish findings on GitHub or Notion"
        ],
        "Phase 5: Interview Preparation": [
            "SQL interview questions: 50 practice problems",
            "Analytical thinking case studies",
            "Metrics and KPI definition questions",
            "Python Pandas interview challenges"
        ]
    },

    "ml engineer": {
        "Phase 1: Foundations": [
            "Python: OOP, decorators, async programming",
            "Linear algebra, probability, and optimization",
            "NumPy, Pandas, Scikit-learn pipelines",
            "SQL and NoSQL database fundamentals"
        ],
        "Phase 2: ML Systems": [
            "PyTorch: tensors, autograd, custom models",
            "Training loops, loss functions, optimizers",
            "Model evaluation, debugging, and profiling",
            "HuggingFace Transformers for NLP/CV"
        ],
        "Phase 3: MLOps & Deployment": [
            "MLflow for experiment tracking",
            "Docker for containerizing ML models",
            "FastAPI for model serving endpoints",
            "CI/CD for ML pipelines with GitHub Actions"
        ],
        "Phase 4: Portfolio Projects": [
            "Train and deploy a transformer-based NLP model",
            "Build an end-to-end ML pipeline with MLflow",
            "Real-time inference service with FastAPI + Docker",
            "Contribute to an open-source ML project"
        ],
        "Phase 5: Interview Preparation": [
            "ML system design: feature stores, serving, monitoring",
            "Deep learning interview questions",
            "Coding: implement backprop from scratch",
            "Paper reading: attention mechanism, BERT, GPT"
        ]
    },

    # ── BACKEND CLUSTER ───────────────────────────────────────────────────────

    "backend developer": {
        "Phase 1: Foundations": [
            "Python or Java: OOP, design patterns, SOLID principles",
            "Data Structures & Algorithms",
            "SQL: joins, indexing, query optimization",
            "HTTP protocol, REST principles, status codes"
        ],
        "Phase 2: API Development": [
            "FastAPI or Spring Boot: routing, middleware, validation",
            "Authentication: JWT, OAuth2, session management",
            "PostgreSQL: schema design, migrations, transactions",
            "Unit testing with pytest or JUnit"
        ],
        "Phase 3: Scalable Backend": [
            "Redis: caching strategies and session storage",
            "Message queues with Kafka or RabbitMQ",
            "Microservices architecture and API gateway",
            "Docker and Docker Compose"
        ],
        "Phase 4: Portfolio Projects": [
            "Build production-grade REST API with auth and DB",
            "Implement real-time notifications with WebSockets",
            "Deploy microservice to AWS EC2 or Railway",
            "Open source contribution to a backend library"
        ],
        "Phase 5: Interview Preparation": [
            "System design: URL shortener, rate limiter, chat app",
            "Database design and normalization questions",
            "Concurrency and thread-safety questions",
            "LeetCode: 75 backend-focused problems"
        ]
    },

    "software engineer": {
        "Phase 1: Core Foundations": [
            "Python or Java: OOP, data structures, algorithms",
            "Git, GitHub, branching strategies",
            "SQL fundamentals and relational databases",
            "Big-O complexity analysis"
        ],
        "Phase 2: Software Development": [
            "Design patterns: Singleton, Factory, Observer",
            "REST API development and consumption",
            "Unit and integration testing",
            "Agile and code review workflows"
        ],
        "Phase 3: Systems & Scale": [
            "Docker for containerization",
            "Basic cloud deployment (AWS or GCP)",
            "CI/CD with GitHub Actions",
            "Monitoring and logging fundamentals"
        ],
        "Phase 4: Portfolio Projects": [
            "Build a full-featured backend application",
            "Contribute to open-source project",
            "Deploy an app with CI/CD pipeline",
            "Write technical blog or documentation"
        ],
        "Phase 5: Interview Preparation": [
            "LeetCode: 100 problems (easy + medium)",
            "System design interview preparation",
            "Behavioral questions using STAR method",
            "Mock technical interviews"
        ]
    },

    # ── FRONTEND CLUSTER ──────────────────────────────────────────────────────

    "frontend developer": {
        "Phase 1: Web Foundations": [
            "HTML5: semantic elements, accessibility, forms",
            "CSS3: Flexbox, Grid, animations, responsive design",
            "JavaScript ES6+: closures, promises, async/await",
            "Browser DevTools and debugging"
        ],
        "Phase 2: React Ecosystem": [
            "React: hooks, context, component patterns",
            "State management with Redux Toolkit or Zustand",
            "TypeScript fundamentals for React",
            "React Query for server state management"
        ],
        "Phase 3: Advanced Frontend": [
            "Next.js: SSR, SSG, API routes, App Router",
            "Performance: lazy loading, code splitting, Web Vitals",
            "Testing with Vitest and React Testing Library",
            "Tailwind CSS and design systems"
        ],
        "Phase 4: Portfolio Projects": [
            "Build a full SPA with auth and API integration",
            "Create a reusable component library",
            "Build and deploy a Next.js app on Vercel",
            "Contribute to an open-source UI library"
        ],
        "Phase 5: Interview Preparation": [
            "JavaScript interview questions: event loop, closures",
            "React patterns: HOC, render props, compound components",
            "Frontend system design: infinite scroll, autocomplete",
            "CSS layout and browser rendering questions"
        ]
    },

    "ui/ux designer": {
        "Phase 1: Design Foundations": [
            "Design principles: typography, color theory, spacing",
            "Figma: frames, components, auto-layout, prototyping",
            "User research methods: interviews, surveys, usability testing",
            "Information architecture and user flows"
        ],
        "Phase 2: UX Process": [
            "Wireframing: low-fi to high-fi progression",
            "Interaction design and micro-animations",
            "Design systems: tokens, components, documentation",
            "Accessibility: WCAG 2.1 guidelines"
        ],
        "Phase 3: Advanced Design": [
            "Responsive design for mobile, tablet, desktop",
            "Prototyping and user testing with Maze or Hotjar",
            "Handoff to developers with Figma Dev Mode",
            "A/B testing design hypotheses"
        ],
        "Phase 4: Portfolio Projects": [
            "End-to-end redesign of a real product",
            "Mobile app design: 10+ screens with prototype",
            "Design system for a fictional brand",
            "Case study write-up on Behance or portfolio site"
        ],
        "Phase 5: Interview Preparation": [
            "Portfolio review: present 2-3 case studies",
            "Design critique: analyze and improve existing UIs",
            "Whiteboard design challenge preparation",
            "Stakeholder communication and presenting decisions"
        ]
    },

    # ── FULLSTACK CLUSTER ─────────────────────────────────────────────────────

    "full stack developer": {
        "Phase 1: Foundations": [
            "JavaScript/TypeScript: ES6+, async, modules",
            "HTML5 and CSS3: responsive design, Flexbox/Grid",
            "SQL: PostgreSQL queries, schema design",
            "Git workflows and GitHub collaboration"
        ],
        "Phase 2: Frontend": [
            "React: hooks, context, component architecture",
            "Next.js: routing, SSR, API routes",
            "Tailwind CSS for rapid UI development",
            "REST API integration and error handling"
        ],
        "Phase 3: Backend": [
            "Node.js and Express.js: routing, middleware",
            "Authentication: JWT, bcrypt, session management",
            "PostgreSQL with Prisma ORM",
            "Input validation and error handling"
        ],
        "Phase 4: Portfolio Projects": [
            "Full-stack SaaS app with auth, DB, and payments",
            "Real-time chat app with WebSockets",
            "Deploy on Railway, Vercel, or AWS",
            "API-first project with Swagger documentation"
        ],
        "Phase 5: Interview Preparation": [
            "Full-stack system design questions",
            "JavaScript and React interview prep",
            "Database design and API design questions",
            "LeetCode: 75 problems (arrays, strings, trees)"
        ]
    },

    # ── CLOUD / DEVOPS CLUSTER ────────────────────────────────────────────────

    "devops engineer": {
        "Phase 1: Linux & Networking": [
            "Linux: file system, permissions, processes, cron",
            "Bash scripting: automation and system tasks",
            "Networking: TCP/IP, DNS, HTTP, firewalls",
            "Git and branching strategies"
        ],
        "Phase 2: Containers & Orchestration": [
            "Docker: images, volumes, networking, Compose",
            "Kubernetes: pods, deployments, services, ingress",
            "Helm charts for K8s package management",
            "Container security best practices"
        ],
        "Phase 3: Cloud & IaC": [
            "AWS: EC2, S3, RDS, Lambda, VPC, IAM",
            "Terraform: infrastructure as code, state management",
            "CI/CD with GitHub Actions and ArgoCD",
            "Secrets management with AWS Secrets Manager"
        ],
        "Phase 4: Monitoring & SRE": [
            "Prometheus and Grafana: metrics and dashboards",
            "ELK stack: log aggregation and alerting",
            "SLOs, SLAs, and incident response",
            "Chaos engineering basics"
        ],
        "Phase 5: Interview Preparation": [
            "DevOps interview: CI/CD, container, cloud questions",
            "Linux troubleshooting scenarios",
            "System design: design a CI/CD pipeline",
            "AWS Solutions Architect concepts"
        ]
    },

    "cloud architect": {
        "Phase 1: Cloud Fundamentals": [
            "AWS core: EC2, S3, RDS, VPC, IAM, Route53",
            "Cloud networking: subnets, security groups, NACLs",
            "Cost optimization: Reserved Instances, Savings Plans",
            "Well-Architected Framework: 6 pillars"
        ],
        "Phase 2: Architecture Patterns": [
            "Microservices vs monolith trade-offs",
            "Event-driven architecture with SQS and SNS",
            "Serverless: Lambda, API Gateway, DynamoDB",
            "Multi-region and disaster recovery strategies"
        ],
        "Phase 3: Advanced Cloud": [
            "Kubernetes on EKS: cluster design and scaling",
            "Terraform for multi-environment infrastructure",
            "Service mesh with Istio",
            "Zero-trust security architecture"
        ],
        "Phase 4: Portfolio Projects": [
            "Design and build a 3-tier AWS architecture",
            "Automate infrastructure with Terraform modules",
            "Build a serverless data pipeline",
            "Document architecture with AWS diagrams"
        ],
        "Phase 5: Certification & Interviews": [
            "AWS Solutions Architect Associate exam prep",
            "Architecture design interview: design Netflix/Uber",
            "Cost and trade-off analysis questions",
            "AWS Professional certification roadmap"
        ]
    },

    # ── CYBERSECURITY CLUSTER ─────────────────────────────────────────────────

    "cybersecurity analyst": {
        "Phase 1: Security Foundations": [
            "Networking: OSI model, TCP/IP, DNS, HTTP/S, firewalls",
            "Linux administration and command line",
            "Cryptography: symmetric, asymmetric, hashing, TLS",
            "CIA triad, security frameworks (NIST, ISO 27001)"
        ],
        "Phase 2: Threat Detection": [
            "SIEM tools: Splunk or Microsoft Sentinel",
            "Log analysis and correlation rules",
            "Intrusion detection with Snort or Suricata",
            "Wireshark for network traffic analysis"
        ],
        "Phase 3: Offensive Basics": [
            "OWASP Top 10 web vulnerabilities",
            "Burp Suite for web application testing",
            "Metasploit for controlled penetration testing",
            "Vulnerability scanning with Nessus or OpenVAS"
        ],
        "Phase 4: Specialization": [
            "Incident response playbooks and forensics",
            "CTF challenges on HackTheBox or TryHackMe",
            "Cloud security: AWS IAM, Security Hub",
            "Malware analysis sandbox (Any.run, Cuckoo)"
        ],
        "Phase 5: Certifications & Interviews": [
            "CompTIA Security+ exam preparation",
            "SOC analyst interview questions",
            "Threat hunting and MITRE ATT&CK framework",
            "Blue team vs red team trade-off questions"
        ]
    },

    # ── DATA ENGINEERING CLUSTER ──────────────────────────────────────────────

    "data engineer": {
        "Phase 1: Foundations": [
            "Python: file I/O, OOP, error handling, virtual envs",
            "SQL advanced: window functions, CTEs, query optimization",
            "Data modelling: star schema, snowflake schema, 3NF",
            "Linux shell scripting for automation"
        ],
        "Phase 2: Data Pipelines": [
            "Apache Airflow: DAGs, operators, scheduling, XComs",
            "ETL vs ELT: design patterns and trade-offs",
            "dbt: data transformations and testing",
            "Data validation with Great Expectations"
        ],
        "Phase 3: Big Data & Streaming": [
            "Apache Spark: RDDs, DataFrames, Spark SQL",
            "Kafka: producers, consumers, topics, partitions",
            "AWS S3, Glue, and Redshift data lake architecture",
            "Google BigQuery or Snowflake for analytics"
        ],
        "Phase 4: Portfolio Projects": [
            "End-to-end Airflow ETL pipeline (raw → warehouse)",
            "Real-time streaming dashboard with Kafka + Spark",
            "dbt project on a public dataset in BigQuery",
            "Build a data lake on AWS S3 with Athena queries"
        ],
        "Phase 5: Interview Preparation": [
            "SQL interview: 50 analytical query problems",
            "Data pipeline design: idempotency, retries, partitioning",
            "System design: design a data warehouse for an e-commerce site",
            "Spark and distributed computing questions"
        ]
    },

}


# ── TRACK BLUEPRINTS — fallback when no exact role match ─────────────────────

TRACK_BLUEPRINTS = {
    "backend": {
        "Phase 1: Foundations": ["Python/Java OOP", "Data Structures & Algorithms", "SQL fundamentals", "HTTP and REST principles"],
        "Phase 2: API Development": ["FastAPI or Express.js", "REST API development", "JWT Authentication", "PostgreSQL integration"],
        "Phase 3: Scalable Systems": ["Redis caching", "Docker containers", "Microservices architecture", "API security and testing"],
        "Phase 4: Portfolio Projects": ["Build production REST API", "Deploy to cloud", "Implement CI/CD"],
        "Phase 5: Interview Preparation": ["System design questions", "Database design", "LeetCode backend problems"]
    },
    "frontend": {
        "Phase 1: Web Foundations": ["HTML5 & CSS3", "JavaScript ES6+", "Responsive design", "Browser DevTools"],
        "Phase 2: React Ecosystem": ["React hooks and patterns", "State management", "TypeScript", "React Query"],
        "Phase 3: Advanced Frontend": ["Next.js", "Performance optimization", "Testing", "Tailwind CSS"],
        "Phase 4: Portfolio Projects": ["Build full SPA", "Component library", "Deploy on Vercel"],
        "Phase 5: Interview Preparation": ["JavaScript interview questions", "React patterns", "Frontend system design"]
    },
    "data_science": {
        "Phase 1: Python & Math": ["Python, NumPy, Pandas", "Statistics and probability", "Linear algebra", "SQL for analytics"],
        "Phase 2: Machine Learning": ["Scikit-learn", "Feature engineering", "Model evaluation", "Hyperparameter tuning"],
        "Phase 3: Advanced ML": ["Deep learning with PyTorch", "NLP fundamentals", "Time series", "XGBoost/LightGBM"],
        "Phase 4: Portfolio Projects": ["End-to-end ML project", "Kaggle competition", "Deploy model as API"],
        "Phase 5: Interview Preparation": ["ML interview questions", "Statistics questions", "SQL challenges"]
    },
    "ai_ml": {
        "Phase 1: Foundations": ["Python OOP", "Linear algebra and calculus", "NumPy and Pandas", "Probability"],
        "Phase 2: Classical ML": ["Scikit-learn pipelines", "Supervised/unsupervised learning", "Feature engineering", "Model evaluation"],
        "Phase 3: Deep Learning": ["PyTorch fundamentals", "CNNs for vision", "RNNs for sequences", "Transfer learning"],
        "Phase 4: Advanced": ["Transformer architecture", "HuggingFace NLP", "MLOps with MLflow", "Model deployment"],
        "Phase 5: Interviews": ["ML system design", "Deep learning questions", "Coding: backprop from scratch"]
    },
    "cloud_devops": {
        "Phase 1: Linux & Networking": ["Linux administration", "Bash scripting", "TCP/IP networking", "Git workflows"],
        "Phase 2: Containers": ["Docker fundamentals", "Kubernetes", "Helm charts", "Container security"],
        "Phase 3: Cloud & IaC": ["AWS core services", "Terraform", "CI/CD pipelines", "Secrets management"],
        "Phase 4: Monitoring": ["Prometheus and Grafana", "ELK stack", "SRE principles", "Incident response"],
        "Phase 5: Interviews": ["DevOps interview questions", "System design: CI/CD", "AWS certification prep"]
    },
    "cybersecurity": {
        "Phase 1: Foundations": ["Networking fundamentals", "Linux administration", "Cryptography basics", "Security frameworks"],
        "Phase 2: Threat Detection": ["SIEM tools", "Log analysis", "IDS/IPS systems", "Wireshark"],
        "Phase 3: Offensive Security": ["OWASP Top 10", "Burp Suite", "Metasploit", "Vulnerability scanning"],
        "Phase 4: Specialization": ["CTF challenges", "Incident response", "Cloud security", "Malware analysis"],
        "Phase 5: Certifications": ["CompTIA Security+", "SOC analyst prep", "MITRE ATT&CK framework"]
    },
    "data_engineering": {
        "Phase 1: Foundations": ["Python and SQL advanced", "Data modelling", "Linux scripting", "Git workflows"],
        "Phase 2: Pipelines": ["Apache Airflow", "ETL/ELT patterns", "dbt transformations", "Data validation"],
        "Phase 3: Big Data": ["Apache Spark", "Kafka streaming", "AWS S3 and Redshift", "BigQuery/Snowflake"],
        "Phase 4: Projects": ["End-to-end ETL pipeline", "Real-time streaming dashboard", "dbt project"],
        "Phase 5: Interviews": ["SQL interview questions", "Pipeline design questions", "Distributed systems"]
    },
    "fullstack": {
        "Phase 1: Foundations": ["JavaScript/TypeScript", "HTML5 & CSS3", "SQL and databases", "Git workflows"],
        "Phase 2: Frontend": ["React and Next.js", "State management", "Tailwind CSS", "API integration"],
        "Phase 3: Backend": ["Node.js and Express", "Authentication and auth", "PostgreSQL with ORM", "Testing"],
        "Phase 4: Projects": ["Full-stack SaaS app", "Real-time features", "Deploy on cloud"],
        "Phase 5: Interviews": ["Full-stack system design", "JS and React questions", "Database design"]
    },
    "systems": {
        "Phase 1: Foundations": ["C/C++ fundamentals", "Memory management", "OS concepts", "Computer architecture"],
        "Phase 2: Systems Programming": ["Linux system calls", "Concurrency and threading", "Network sockets", "File systems"],
        "Phase 3: Performance": ["Profiling and optimization", "Rust programming", "GDB debugging", "Security in systems code"],
        "Phase 4: Projects": ["Build a shell in C", "HTTP server implementation", "Concurrent key-value store"],
        "Phase 5: Interviews": ["Systems design questions", "Low-level coding challenges", "OS and networking deep dives"]
    }
}


# ── Skill → Phase keyword routing ────────────────────────────────────────────

SKILL_PHASE_MAP = {
    "python": "Phase 1", "java": "Phase 1", "sql": "Phase 1",
    "c": "Phase 1", "c++": "Phase 1", "javascript": "Phase 1",
    "typescript": "Phase 1", "statistics": "Phase 1", "numpy": "Phase 1",
    "pandas": "Phase 1", "linux": "Phase 1", "math": "Phase 1",
    "react": "Phase 2", "fastapi": "Phase 2", "django": "Phase 2",
    "flask": "Phase 2", "express": "Phase 2", "node": "Phase 2",
    "rest api": "Phase 2", "postgresql": "Phase 2", "mongodb": "Phase 2",
    "matplotlib": "Phase 2", "seaborn": "Phase 2", "airflow": "Phase 2",
    "dbt": "Phase 2", "jwt": "Phase 2", "tableau": "Phase 2",
    "power bi": "Phase 2", "scikit": "Phase 3", "sklearn": "Phase 3",
    "docker": "Phase 3", "kubernetes": "Phase 3", "redis": "Phase 3",
    "kafka": "Phase 3", "terraform": "Phase 3", "aws": "Phase 3",
    "spark": "Phase 3", "microservices": "Phase 3", "xgboost": "Phase 3",
    "lightgbm": "Phase 3", "next.js": "Phase 3", "nextjs": "Phase 3",
    "tensorflow": "Phase 3", "pytorch": "Phase 3",
    "huggingface": "Phase 4", "mlflow": "Phase 4", "transformers": "Phase 4",
    "system design": "Phase 5", "dsa": "Phase 1", "algorithms": "Phase 1",
}


def get_blueprint(role_title: str, track: str) -> dict:
    """Look up role-specific blueprint first, then track fallback."""
    key = role_title.lower().strip()

    # Try exact match
    if key in ROLE_BLUEPRINTS:
        return ROLE_BLUEPRINTS[key]

    # Try partial match (e.g. "Senior Data Scientist" → "data scientist")
    for role_key in ROLE_BLUEPRINTS:
        if role_key in key or key in role_key:
            return ROLE_BLUEPRINTS[role_key]

    # Track fallback
    track_key = track.lower().strip()
    if track_key in TRACK_BLUEPRINTS:
        return TRACK_BLUEPRINTS[track_key]

    return TRACK_BLUEPRINTS.get("fullstack")


def inject_missing_skills(blueprint: dict, missing_skills: list) -> dict:
    """Inject missing skills into the most relevant phase."""
    enriched = {phase: list(tasks) for phase, tasks in blueprint.items()}
    phase_keys = list(enriched.keys())

    for skill in missing_skills:
        skill_lower = skill.lower().strip()

        # Skip if already covered
        if any(skill_lower in t.lower() for tasks in enriched.values() for t in tasks):
            continue

        target_phase = None
        for keyword, phase_prefix in SKILL_PHASE_MAP.items():
            if keyword in skill_lower:
                for pk in phase_keys:
                    if phase_prefix in pk:
                        target_phase = pk
                        break
                if target_phase:
                    break

        # Default: Phase 2 (core tools)
        if not target_phase:
            for pk in phase_keys:
                if "Phase 2" in pk or "2" in pk:
                    target_phase = pk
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
        topic    = section.get("topic") or section.get("phase") or "Learning Phase"
        raw_tasks = section.get("tasks") or section.get("steps") or []
        tasks = []
        for t in raw_tasks:
            if isinstance(t, str):
                tasks.append({"task": t, "duration": "2 weeks"})
            else:
                title   = t.get("task") or t.get("title") or "Task"
                tools   = t.get("platforms") or t.get("tools") or ""
                project = t.get("project_idea") or ""
                prep    = t.get("interview_prep") or ""
                enhanced = title + (f" (Tools: {tools})" if tools else "")
                tasks.append({"task": enhanced, "duration": t.get("duration") or "2 weeks",
                               "project": project, "prep": prep})
        if tasks:
            result.append({"topic": topic, "tasks": tasks})
    return result


# ══════════════════════════════════════════════════════════════════════════════
# CORE GENERATION
# ══════════════════════════════════════════════════════════════════════════════

def generate_roadmap_llm(user_id, role, skill_gap):

    role_title  = role.get("title", "Software Engineer")
    track       = role.get("track", "fullstack").lower()

    missing_skills = skill_gap.get("missing_skills", [])
    missing_tech   = skill_gap.get("missing_technologies", [])
    all_missing    = list(set(missing_skills + missing_tech))

    # ── Strip ESCO soft/generic skills — never appear in roadmap ─────────────
    BLOCKED_SKILLS = {
        "active learning", "active listening", "complex problem solving",
        "coordination", "critical thinking", "equipment maintenance",
        "equipment selection", "installation", "instructing",
        "judgment and decision making", "learning strategies",
        "management of financial resources", "management of material resources",
        "management of personnel resources", "mathematics", "monitoring",
        "negotiation", "operation and control", "operations analysis",
        "operations monitoring", "persuasion", "quality control analysis",
        "reading comprehension", "repairing", "science", "service orientation",
        "social perceptiveness", "speaking", "systems analysis",
        "systems evaluation", "technology design", "time management",
        "troubleshooting", "writing", "programming", "communication",
        "teamwork", "leadership", "adaptability", "problem solving",
    }
    all_missing = [s for s in all_missing if s.lower().strip() not in BLOCKED_SKILLS]

    # STEP 1: get role-specific blueprint
    blueprint = get_blueprint(role_title, track)

    # STEP 2: inject missing skills into right phases
    enriched_blueprint = inject_missing_skills(blueprint, all_missing)

    # STEP 3: ask Gemini ONLY to enrich task descriptions
    blueprint_json = json.dumps(
        [{"phase": p, "topics": t} for p, t in enriched_blueprint.items()],
        indent=2
    )

    prompt = f"""You are a Senior Technical Lead at a top tech company.

You have been given a FIXED roadmap structure for a {role_title}.
Your ONLY job is to write enriched, specific task descriptions for each topic.

ROLE: {role_title}
TRACK: {track}

FIXED STRUCTURE:
{blueprint_json}

RULES:
- DO NOT change or reorder phase names
- DO NOT add or remove phases  
- Every task must mention a specific tool, library, concept, or platform
- Keep each task description to 1 clear sentence
- Durations must be realistic (1-4 weeks based on complexity)
- For Phase 4 tasks: always include a concrete project idea
- For Phase 5 tasks: always include a specific interview tip

OUTPUT — return ONLY a JSON array:
[
  {{
    "topic": "exact phase name from input",
    "tasks": [
      {{
        "task": "Specific 1-sentence task mentioning real tools",
        "platforms": "tool1, tool2",
        "project_idea": "concrete project (Phase 4 only)",
        "interview_prep": "specific tip (Phase 5 only)",
        "duration": "X weeks"
      }}
    ]
  }}
]

ONLY RETURN JSON."""

    try:
        response = client.models.generate_content(
            model="gemini-2.0-flash-lite",
            contents=prompt
        )
        raw_text = response.text.strip()
        print(f"\n===== GEMINI ROADMAP ({role_title}) =====")
        print(raw_text[:1500])
        print("==========================================\n")

        match = re.search(r"\[\s*\{.*\}\s*\]", raw_text, re.DOTALL)
        if not match:
            raise ValueError("No JSON found")

        parsed  = json.loads(match.group(0))
        roadmap = normalise_roadmap(parsed)

        if not roadmap:
            raise ValueError("Empty after normalise")

        return roadmap

    except Exception as e:
        print(f"⚠️  Gemini enrichment failed ({e}) — using blueprint directly")
        return blueprint_to_roadmap(enriched_blueprint)


def blueprint_to_roadmap(blueprint: dict) -> list:
    durations = ["2 weeks", "3 weeks", "3 weeks", "4 weeks", "2 weeks"]
    roadmap = []
    for i, (phase, tasks) in enumerate(blueprint.items()):
        dur = durations[i] if i < len(durations) else "2 weeks"
        roadmap.append({"topic": phase, "tasks": [{"task": t, "duration": dur} for t in tasks]})
    return roadmap


# ── DB ────────────────────────────────────────────────────────────────────────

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
    cur.execute("SELECT topic, task, duration FROM user_roadmap WHERE user_id = %s ORDER BY topic", (user_id,))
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
    cur.execute("UPDATE user_roadmap SET completed = TRUE WHERE user_id = %s AND task = %s", (user_id, task))
    conn.commit()
    conn.close()
    return {"status": "success"}