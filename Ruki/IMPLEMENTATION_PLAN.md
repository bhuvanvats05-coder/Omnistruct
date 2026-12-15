# 🚀 IMPLEMENTATION PLAN: AI-Powered Student Career Development & Mentorship Platform

## Overview & Execution Strategy

This implementation plan outlines the phased transformation of **Rukie** from a prototype campus copilot into an enterprise-grade AI career ecosystem. Each phase is designed to be **incremental, testable, and self-contained**, strictly preserving the working Python/Flask stack and the live Railway deployment.

---

## Phase Matrix & Dependency Graph

```
┌────────────────────────────────────────────────────────┐
│ Phase 0: Project Audit & Architectural Specification   │ (Complete)
└───────────────────────────┬────────────────────────────┘
                            │
┌───────────────────────────▼────────────────────────────┐
│ Phase 1: Working Student Foundation                    │
│ - SQLite DB & Auth Middleware (JWT/Sessions)           │
│ - Multi-Turn Conversational Onboarding Agent           │
│ - Resume Parsing, Skill Extraction & Audit Engine      │
│ - Persistent, Editable Student Profile Storage         │
└───────────────────────────┬────────────────────────────┘
                            │
┌───────────────────────────▼────────────────────────────┐
│ Phase 2: Network-Aware Personalized Roadmap Engine     │
│ - Skill-Gap Diagnostic Engine                          │
│ - Explainable Network Matching (Real Senior Benchmark) │
│ - Dynamic Roadmap Generation & Prerequisite Ordering   │
│ - Adaptive Self-Healing Schedule Integration           │
└───────────────────────────┬────────────────────────────┘
                            │
┌───────────────────────────▼────────────────────────────┐
│ Phase 3: Skill Workspace, Evidence Vault & CareerIndex │
│ - Interactive In-Chat Skill Cards ("Start Learning")   │
│ - Dedicated 4-Week Skill Workspace & Syllabus          │
│ - Evidence Upload System (GitHub, Certificates, Tests) │
│ - Transparent, Versioned CareerIndex Engine (0-100)    │
└───────────────────────────┬────────────────────────────┘
                            │
┌───────────────────────────▼────────────────────────────┐
│ Phase 4: Skill-Aware Learning Assistant                │
│ - Workspace-Embedded AI Tutor (Level-Adapted Pedagogy) │
│ - Problem Diagnosis & Concept Explanation              │
│ - Learning History Context Retention                   │
└───────────────────────────┬────────────────────────────┘
                            │
┌───────────────────────────▼────────────────────────────┐
│ Phase 5: Multi-Role Network & 6-Step Escalation        │
│ - Network Node & Edge Schema (23 Verified Seniors)     │
│ - Consent-Gated Help Request Generation                │
│ - Mentor Advice Collection & In-App Connect            │
│ - Multi-Role Access (Student, Mentor, Professor, Admin)│
└───────────────────────────┬────────────────────────────┘
                            │
┌───────────────────────────▼────────────────────────────┐
│ Phase 6: End-to-End Integration, UI Polish & Testing   │
│ - Complete 18-Step Journey Validation                  │
│ - Automated Test Suite (`tests/test_full_platform.py`) │
│ - Production Deployment Update on Railway              │
└────────────────────────────────────────────────────────┘
```

---

## Detailed Phase Breakdown

### PHASE 1 — WORKING STUDENT FOUNDATION
* **Goal**: Enable secure student signup, login, multi-turn conversational onboarding, resume upload extraction, and persistent database storage.
* **Deliverables**:
  - `core/db/models.py` & `core/db/database.py`: SQLite relational database with tables `users`, `student_profiles`, `resumes`, `skills`.
  - `core/auth/service.py`: Password hashing, session/token management, and RBAC authentication endpoints (`/api/auth/register`, `/api/auth/login`, `/api/auth/me`).
  - `core/ai/onboarding_agent.py`: Conversational onboarding agent conducting dynamic, multi-turn interviews (Academic, Technical, Ambitions, Interests, Constraints).
  - `core/ai/resume_parser.py`: PDF/text extractor parsing education, skills, projects, and auditing unverified claims.
  - Endpoints:
    - `POST /api/onboarding/chat` (Multi-turn progressive dialogue)
    - `POST /api/onboarding/upload-resume` (Resume upload, entity extraction & audit)
    - `GET /api/student/profile` & `PUT /api/student/profile` (Editable profile CRUD)
* **Verification & Acceptance**:
  - Test registration, multi-turn onboarding interview, resume extraction, and persistence across session restarts.

---

### PHASE 2 — NETWORK-AWARE ROADMAP GENERATION
* **Goal**: Analyze student profile and target role to generate a dynamic, explainable roadmap tailored to their skill gaps, available hours, and senior benchmarks.
* **Deliverables**:
  - `core/ai/skill_gap_engine.py`: Evaluates student verified/declared skills against role requirements (e.g. SDE-1, Data Engineer).
  - `core/ai/roadmap_agent.py`: Generates custom roadmap milestones with prerequisite graphs, estimated hours, and explanations for *why* each skill is placed.
  - Database persistence: `roadmaps`, `roadmap_milestones`.
  - Endpoints:
    - `POST /api/roadmap/generate` (Dynamic synthesis with explainability)
    - `GET /api/roadmap/current` (Loads active student roadmap)
    - `PUT /api/roadmap/recalibrate` (Recalibrates schedule based on progress)
* **Verification & Acceptance**:
  - Confirm generated roadmap contains prerequisite relationships, personalized hours, and cites senior benchmarks.

---

### PHASE 3 — SKILL LEARNING WORKSPACE, EVIDENCE & CAREERINDEX
* **Goal**: Deliver interactive skill cards in chat, dedicated 4-week learning workspaces, evidence uploads, and an explainable 0–100 CareerIndex.
* **Deliverables**:
  - In-chat interactive skill cards with "Start Learning" deep link to dedicated workspace.
  - Skill Workspace UI: Weekly syllabus, topics, recommended resources, practical exercises, and status toggles.
  - `core/ai/evidence_evaluator.py`: Validates uploaded proofs (GitHub URLs, certificates, scores) and enforces verification tiers (self-reported, artifact-verified, network-verified).
  - `core/career_index.py`: Configurable 0–100 scoring model:
    - Role-aligned skill proficiency: 40%
    - Verified assessments & proofs: 25%
    - Practical projects & code: 20%
    - Learning consistency: 10%
    - Mentorship & collaboration: 5%
  - CareerIndex history logging and transparent score breakdown.
  - Endpoints:
    - `GET /api/skills/:id/workspace`
    - `POST /api/skills/:id/milestones/:m_id/submit-evidence`
    - `GET /api/career-index/history`
* **Verification & Acceptance**:
  - Upload an artifact, verify evidence storage, and confirm that CareerIndex recalculates deterministically with an explanation.

---

### PHASE 4 — SKILL-AWARE AI LEARNING ASSISTANT
* **Goal**: Embed a context-aware AI tutor directly within the skill workspace that understands the student's current milestone and learning doubts.
* **Deliverables**:
  - `core/ai/learning_assistant.py`: Topic-level concept tutor adapted to the student's proficiency level.
  - Integration with previous student mistakes, quiz doubts, and assigned resources.
  - Endpoint: `POST /api/skills/:id/ask-assistant`.
* **Verification & Acceptance**:
  - Ask targeted questions on a specific skill topic (e.g., "Explain how LRU cache eviction works in C++") and verify that answers are pedagogical and reference the assigned materials.

---

### PHASE 5 — NETWORK MENTORSHIP & 6-STEP ESCALATION
* **Goal**: Implement the complete 6-step escalation loop, consent-gated help requests, and multi-role network matching.
* **Deliverables**:
  - Ingestion of 23 verified senior alumni records into `network_nodes`.
  - `core/ai/problem_triage.py`: Step 1 (Understand issue) & Step 2 (Attempt direct solution).
  - `core/ai/network_matcher.py`: Step 3 (Explainable network search).
  - `core/db/models.py`: `help_requests`, `mentor_responses`, `mentorship_connections`.
  - Step 4 (Consent-gated help request formulation), Step 5 (Advice collection), and Step 6 (1:1 direct connection).
  - Multi-role support: Student, Professor, Mentor, Admin views.
  - Endpoints:
    - `POST /api/escalation/triage`
    - `POST /api/escalation/consent-submit`
    - `GET /api/network/matched-mentors`
    - `POST /api/network/connect-request`
* **Verification & Acceptance**:
  - Simulate student getting stuck, verify consent modal appears before any data is posted, and verify mentor response is collected and attributed.

---

### PHASE 6 — INTEGRATION, TEST SUITE & LIVE DEPLOYMENT
* **Goal**: Connect all modules into a seamless unified application, execute comprehensive end-to-end tests, and update the live Railway deployment.
* **Deliverables**:
  - `tests/test_full_platform.py`: Automated tests covering all 18 journey steps.
  - Updated frontend with navigation: Dashboard, AI Mentor, My Roadmap, My Skills, CareerIndex, Network & Mentors, Help Requests, Profile.
  - Deployment verification on Railway production domain.

