# 🔍 PROJECT AUDIT: AI-Powered Student Career Development & Mentorship Platform (Rukie)

**Audit Date**: November 2026  
**Auditor**: Senior Full-Stack & AI Systems Architect  
**Repository**: `c:\Users\bhanu\Downloads\Ruki`  
**Current Production Deployment**: `https://upbeat-benevolence-production-43bf.up.railway.app`

---

## 1. Executive Summary

This audit assesses the existing codebase of **Rukie (Student-Centric Career Copilot)** against the comprehensive requirements for the **AI-Powered Personalized Student Career Development & Mentorship Platform**. 

The current project contains a working foundation built on Flask and Python, with custom NLP and algorithmic engines (`core/`), static dataset files (`data/` and `data extraction/`), and a clean, mobile-responsive web interface (`templates/index.html`). The core value proposition—ground truth from the NIT Surathkal campus network, two-tier AI query handling, proof-of-work tracking, and self-healing weekly planning—is partially implemented. 

However, to transition from a prototype copilot into an enterprise-grade personalized career and mentorship ecosystem, several critical architectural layers must be introduced:
1. **Persistent relational data layer** (replacing in-memory single-student state with SQLite / PostgreSQL).
2. **True conversational onboarding & resume parsing engine**.
3. **Dynamic personalized roadmap generator** linked to individual skill gaps and prerequisite dependency trees.
4. **Dedicated skill learning workspaces** with weekly syllabi, evidence upload verification, and skill-specific AI assistance.
5. **Configurable CareerIndex scoring engine** with historical score snapshots and explainability.
6. **Multi-role network mentorship system** (Student, Professor, Mentor, Admin) with structured problem escalation, consent-gated help requests, and bidirectional connection workflows.

---

## 2. Existing Codebase & Technology Stack Inventory

| Component | Current Technology | File Path | Status |
| :--- | :--- | :--- | :--- |
| **Backend Framework** | Flask 3.1.2 + Gunicorn 23.0 | `app.py`, `Procfile`, `Dockerfile` | Functional, deployed on Railway |
| **CORS Handling** | `flask-cors` + manual header hook | `app.py` | Functional |
| **Query Triage Engine** | Regex & rule-based classifier | `core/classifier.py` | Functional for keyword triage |
| **Strategic RAG Advisor** | TF-IDF + Cosine Similarity (scikit-learn) | `core/strategic_advisor.py` | Functional over local JSON data |
| **Adaptive Planner** | Constraint satisfaction heuristic | `core/adaptive_planner.py` | Functional, simulates self-healing |
| **Career Index** | Deterministic 4-pillar calculator | `core/career_index.py` | Functional, 1000-point composite |
| **Reality Check Engine**| Stage-based benchmark gap analyzer | `core/reality_check.py` | Functional for NITK SDE stage |
| **Mock Interview Engine**| Rule-based heuristics evaluator | `core/mock_interviewer.py` | Functional for company question bank |
| **Frontend UI** | HTML5 + Vanilla JS + Inter font | `templates/index.html` | Clean SPA with 6 tabs |
| **Containerization** | Docker (`python:3.11-slim`) | `Dockerfile`, `.dockerignore` | Active in production |
| **Data Extraction Pipeline** | BeautifulSoup4 web/HAR parser | `data extraction/iris_extractor.py` | Functional for IRIS NITK data |

---

## 3. Dataset Audit & Reference Data Inspection

As required by Core Feature 2 and Phase 0, we conducted a rigorous inspection of all reference files located in `data/` and `data extraction/`:

### 3.1 `data/nitk_senior_journeys.json` (38 KB, 23 records)
* **Entities**: Alumni / Senior students from NIT Surathkal.
* **Branches represented**: Computer Science (CSE), Information Technology (IT), Electronics (ECE), Artificial Intelligence (AI), Civil Engineering.
* **Attributes**: `id`, `name`, `college`, `branch`, `batch` (2024–2026), `placed_company` (Microsoft, DE Shaw, Sprinklr, SIXT, Nexthop.ai, Harness.io, GEP Solutions, Eternal, Amazon, Oracle, Google), `role`, `package_lpa` (₹20 LPA – ₹55 LPA), `cgpa`, `quote`, `milestones` (semesters 1–8 with tasks and LeetCode counts), `verified_artifacts` (GitHub URLs, offer letters, LeetCode ratings), `top_resources`.
* **Nature of relationships**: Implicit mentor matching by branch and company. Explicit milestone progression.

### 3.2 `data extraction/iris_reviews_full.json` (350 KB, 10 deep debriefs)
* **Entities**: Raw and parsed senior interview debriefs extracted from the IRIS NITK Gyan Placement portal.
* **Attributes**: `student_name`, `company`, `branch`, `grad_year`, `degree`, `full_experience_text`, `Job Profile`, `Job Location`, `Selection Procedure`, `Your Way of Preparation`, `Overall Experience`, `Advice for the particular company`, `General Tips for Placement Season`.
* **Value**: 100% authentic ground-truth statements and verbatim interview questions from campus drives.

### 3.3 `data/nitk_company_interviews.json` (26 KB, 19 companies)
* **Entities**: Recruiter profiles for NITK on-campus drives.
* **Attributes**: `company`, `role`, `campus`, `batch`, `eligibility`, `hiring_process` (rounds, platforms, topics), `actual_questions` (question, difficulty, senior tips).

### 3.4 `data/sde_roadmaps.json` (10.6 KB, 3 core archetypes)
* **Entities**: Curated roadmaps:
  1. `roadmap-nitk-standard-sde` (4-semester deep dive)
  2. `roadmap-nitk-fast-track-sde` (16-week intensive 3rd year sprint)
  3. `roadmap-nitk-mech-ece-pivot` (Non-circuital bridge to SDE)
* **Attributes**: Phases, modules, estimated hours, tasks, required proofs.

### 3.5 `data/small_blockers_faq.json` & `data/opportunities_calendar.json`
* **Entities**: High-frequency developer stuck-points (Git, CORS, Docker, C++ pointers) and placement drive opening/closing deadlines.

### 3.6 Dataset Findings & Crucial Boundaries
* **What is present**: Highly authentic, verified alumni journeys, company interview question pools, and stage-specific coding milestones from NIT Surathkal.
* **What is NOT present in the seed files**: Professor/faculty profiles and explicit graph edges (e.g. `Professor X -> teaches -> Course Y`, `Student A -> mentored_by -> Professor B`).
* **Rule 8 Adherence**: In accordance with the instruction *"Never fabricate student data, professor profiles, network connections... If a relationship or expertise is not supported by the dataset, do not invent it"*, we will **NOT** invent fake professor identities or synthetic connections. Instead, we will construct a clean, extensible **Network Data Model** (`NetworkNode` and `NetworkEdge`) that houses the 23 verified senior alumni as active mentors, while providing documented onboarding and ingestion pathways for genuine faculty profiles and student peer-mentors.

---

## 4. Gap Analysis: Existing vs. Required Features

| Core Feature | Existing State | Required Future State | Gap Severity |
| :--- | :--- | :--- | :--- |
| **Data Persistence & Auth** | Single in-memory dict `active_student` in `app.py`. No login or session tokens. | SQLite database with SQLAlchemy/Peewee ORM, password hashing, JWT/session auth, multi-tenant student profiles. | **Critical** |
| **1. Intelligent Onboarding** | Quick modal form with 5 basic inputs (name, branch, semester, leetcode, projects). | Progressive multi-turn conversational AI mentor collecting Academic, Skills, Ambitions, Interests, Constraints + Resume parser. | **High** |
| **2. Personalized Roadmap** | Static JSON selection from 3 templates. | Dynamic gap-analyzed roadmap tailored to student's exact abilities, target roles, daily hours, and prerequisite skill trees. | **High** |
| **3. Skill Selection in Chat** | Pre-written text responses with static links. | Interactive rich skill cards rendered directly inside conversation with "Start Learning" deep link to dedicated workspace. | **High** |
| **4. Skill Learning Workspace** | Non-existent; clicking a task only marks it done in-memory. | Dedicated workspace per skill: weekly syllabus, topic tracker, evidence upload (files/links), and skill-aware AI assistant. | **Critical** |
| **5. CareerIndex Engine** | Hardcoded 1000-pt formula based on dummy task counts. | Configurable, transparent 0–100 or 1000 index with score history, evidence weighting (unverified vs verified), and explainability. | **Medium** |
| **6. Problem Escalation & Mentorship** | Static "Senior Connect" card output upon low similarity. | 6-step escalation: understand -> solve directly -> search network -> consent-gated help request -> collect human advice -> 1:1 connect. | **High** |
| **7. Multi-Role Network** | Read-only listing of senior journeys. | Role-based portal (Student, Professor, Mentor, Admin) with profile management, help request queues, and connection permissions. | **High** |

---

## 5. Architectural & Technical Constraints

1. **Environment Compatibility**: The host system is Windows with Python 3.12/3.14. External tools like `git` and `node` are not installed in the system PATH; therefore, all backend logic, database migrations, and testing must execute cleanly via standard Python scripts.
2. **Production Hosting**: The project is live on Railway (`0.0.0.0:5000` via Docker). Any database introduced must be SQLite (self-contained file) or compatible with cloud deployment without breaking the live container. SQLite with foreign key enforcement is the optimal, zero-dependency choice.
3. **LLM Provider Abstraction**: We must implement an AI provider adapter interface (supporting Gemini API, Anthropic, or OpenAI via environment variables `GEMINI_API_KEY` / `OPENAI_API_KEY`), with deterministic fallback heuristic engines so the platform operates reliably even in offline or unauthenticated environments.

---

## 6. Audit Verdict

The existing repository has a solid conceptual foundation, valid domain datasets, and a running deployment. Phase 1 must immediately introduce the relational database and authentication layer, followed by modularizing the AI services to support true conversational onboarding, dynamic roadmapping, dedicated skill workspaces, and consent-driven network escalation.

