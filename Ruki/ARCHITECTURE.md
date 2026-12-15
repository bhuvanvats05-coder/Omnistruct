# 🏛️ SYSTEM ARCHITECTURE: AI-Powered Student Career Development & Mentorship Platform

## 1. High-Level Architecture Overview

Rukie is structured as a **hybrid deterministic-agentic platform**. Pure mathematical calculations, access control, database persistence, and state transitions are handled strictly by deterministic Python backend services. Conversational interaction, contextual guidance, resume extraction, diagnostic reasoning, and mentorship matching synthesis are orchestrated by modular AI agents using structured schema validation.

```mermaid
flowchart TD
    subgraph Client["Presentation Layer (Mobile-Responsive Web Client)"]
        UI_Dash["Dashboard"]
        UI_Chat["AI Mentor & Onboarding Chat"]
        UI_Roadmap["My Dynamic Roadmap"]
        UI_Workspace["Dedicated Skill Workspace"]
        UI_Index["CareerIndex & Evidence Tracker"]
        UI_Network["Network & Mentors Directory"]
        UI_Help["Help Requests & Escalations"]
    end

    subgraph API["Application & Routing Layer (Flask REST API)"]
        Auth_Middleware["Auth & RBAC Middleware (JWT / Session)"]
        Route_Student["/api/student/*"]
        Route_Onboard["/api/onboarding/*"]
        Route_Roadmap["/api/roadmap/*"]
        Route_Skill["/api/skills/*"]
        Route_Evidence["/api/evidence/*"]
        Route_Escalation["/api/escalation/*"]
        Route_Network["/api/network/*"]
    end

    subgraph Core_AI["Modular AI Intelligence Core"]
        Agent_Onboard["Onboarding & Assessment Agent"]
        Parser_Resume["Resume Extraction & Audit Engine"]
        Engine_Gap["Skill Gap & Diagnostic Engine"]
        Agent_Roadmap["Dynamic Roadmap Generator"]
        Engine_SkillCard["In-Chat Skill Card Dispatcher"]
        Assistant_Skill["Skill Learning Assistant"]
        Engine_Triage["Problem Classification & Triage"]
        Engine_NetworkMatch["Explainable Network Matcher"]
        Provider_Adapter["AI Provider Abstraction (Gemini / Anthropic / OpenAI / Heuristic)"]
    end

    subgraph Deterministic_Core["Deterministic Business Logic Engines"]
        Engine_Index["CareerIndex Scoring Engine (0-100 Configurable)"]
        Engine_Planner["Self-Healing Adaptive Planner"]
        Engine_Evidence["Evidence Evaluation & Verification Workflow"]
        Engine_Consent["Consent & Privacy Guardian"]
    end

    subgraph Storage["Persistence & Knowledge Layer (SQLite / JSON)"]
        DB[(Relational DB: SQLite / Postgres)]
        Store_Network[(Verified Alumni & Mentor Network)]
        Store_Interviews[(NITK Company Interview Debriefs)]
        Store_Roadmaps[(Curated SDE Skill Graph)]
        Store_Blockers[(Technical Blocker Patterns)]
        Store_Uploads[("Secure Evidence & Resume File Vault")]
    end

    %% Client to API
    UI_Dash --> Route_Student
    UI_Chat --> Route_Onboard
    UI_Chat --> Route_Escalation
    UI_Roadmap --> Route_Roadmap
    UI_Workspace --> Route_Skill
    UI_Workspace --> Route_Evidence
    UI_Network --> Route_Network

    %% API to Middleware & Core
    Route_Student --> Auth_Middleware
    Route_Onboard --> Agent_Onboard
    Route_Onboard --> Parser_Resume
    Route_Roadmap --> Agent_Roadmap
    Route_Skill --> Assistant_Skill
    Route_Evidence --> Engine_Evidence
    Route_Escalation --> Engine_Triage
    Route_Network --> Engine_NetworkMatch

    %% AI Modules to Provider Adapter
    Agent_Onboard --> Provider_Adapter
    Parser_Resume --> Provider_Adapter
    Agent_Roadmap --> Provider_Adapter
    Assistant_Skill --> Provider_Adapter
    Engine_Triage --> Provider_Adapter

    %% Connections to Deterministic
    Agent_Roadmap --> Engine_Gap
    Agent_Roadmap --> Engine_Planner
    Engine_Evidence --> Engine_Index
    Engine_Triage --> Engine_NetworkMatch
    Engine_NetworkMatch --> Engine_Consent

    %% Data Flow
    Auth_Middleware --> DB
    Engine_Index --> DB
    Engine_Evidence --> Store_Uploads
    Engine_NetworkMatch --> Store_Network
    Agent_Roadmap --> Store_Roadmaps
    Engine_Triage --> Store_Blockers
```

---

## 2. Separation of Responsibilities: Deterministic vs. AI

A foundational principle of this architecture is **never allowing the LLM to invent records, fabricate scores, bypass security checks, or directly manipulate database state**.

| Responsibility | Handling Mechanism | Rationale |
| :--- | :--- | :--- |
| **Authentication & Permissions** | Deterministic (JWT, password hashes, RBAC) | Security-critical; cannot rely on model interpretation. |
| **CareerIndex Calculation** | Deterministic (`CareerIndexEngine`) | Must be 100% mathematically reproducible, auditable, and transparent. |
| **Adaptive Scheduling** | Deterministic (`AdaptiveWeeklyPlanner`) | Mathematical constraint satisfaction based on student daily hours. |
| **Evidence Validation** | Deterministic (`EvidenceWorkflow`) | File size checks, mime-type verification, URL domain checking. |
| **Consent Enforcement** | Deterministic (`ConsentGuardian`) | Strict boolean database gate before data is routed to a mentor. |
| **Conversational Onboarding** | AI Agent (`OnboardingAgent`) | Natural multi-turn dialogue that adapts dynamically to student responses. |
| **Resume Parsing & Auditing** | AI Module (`ResumeParser`) | Unstructured PDF/text extraction, gap identification, anomaly detection. |
| **Skill Explanation & Tutoring** | AI Assistant (`SkillLearningAssistant`) | Pedagogy tailored to the student's exact level and doubts. |
| **Explainable Network Matching** | Hybrid (Vector match + deterministic filters) | Discovers similar journeys and synthesizes human-readable match rationales. |

---

## 3. Modular AI Subsystem Specification

To prevent monolithic prompts and maintain strict separation of concerns, the intelligence layer is decomposed into 12 specialized modules:

```
core/
├── ai/
│   ├── provider.py             # Provider Abstraction (Gemini / Anthropic / OpenAI / Heuristic)
│   ├── onboarding_agent.py     # Multi-turn conversational onboarding & profiling
│   ├── resume_parser.py        # PDF/text resume parser & claim auditor
│   ├── skill_gap_engine.py     # Diagnoses missing vs target role competencies
│   ├── roadmap_agent.py        # Dynamic roadmap synthesizer with rationale
│   ├── skill_card_engine.py    # Dispatches rich in-chat interactive skill cards
│   ├── learning_assistant.py   # Context-aware tutor for dedicated skill workspace
│   ├── evidence_evaluator.py   # Heuristic & LLM review for uploaded artifacts
│   ├── problem_triage.py       # Classifies conceptual, technical, or strategic blocks
│   └── network_matcher.py      # Computes explainable student-mentor similarity scores
```

### 3.1 AI Provider Abstraction (`core/ai/provider.py`)
Provides a unified interface `AIProvider` with methods `generate_text()`, `generate_structured(schema)`, and `embed_text()`. Supports:
- **Google Gemini API** (`GEMINI_API_KEY`)
- **Anthropic Claude API** (`ANTHROPIC_API_KEY`)
- **OpenAI API** (`OPENAI_API_KEY`)
- **Deterministic Offline Fallback**: Rule-based fallback when no external API credentials are provided, ensuring the platform remains fully testable offline without silent failures.

---

## 4. Problem Escalation & Mentorship Workflow (The 6-Step Loop)

```mermaid
sequenceDiagram
    autonumber
    actor Student
    participant Chat as AI Mentor / Copilot
    participant Triage as Problem Triage Engine
    participant Network as Network Matcher
    participant Consent as Consent Guardian
    participant Mentor as Senior / Professor Mentor

    Student->>Chat: "I'm stuck on gradient descent in ML module 3"
    Chat->>Triage: Analyze query & student learning history
    Triage-->>Chat: Issue: Conceptual (Gradient Descent / Cost Function)
    
    rect rgb(30, 35, 50)
        Note over Chat,Student: Step 2: Immediate Resolution Attempt
        Chat->>Student: Explains with simpler intuition + step-by-step math exercise
    end

    opt Student is still stuck
        Student->>Chat: "I tried that, but I still don't get the learning rate step"
        Chat->>Network: Search network (Professors, Seniors, Peers with verified ML skill)
        Network-->>Chat: Matched: Purav J. (Senior with verified ML & Deep Learning)
        
        rect rgb(45, 30, 45)
            Note over Chat,Consent: Step 4: Consent-Gated Request Formulation
            Chat->>Student: "I found Purav J. who completed this exact project. Here is a draft help request. Do you consent to share this?"
            Student->>Consent: Approve Help Request
        end
        
        Consent->>Mentor: Post to Mentor's Help Queue (Anonymized / Context-only)
        Mentor->>Chat: Mentor submits written advice / code suggestion
        Chat->>Student: Synthesizes & delivers mentor advice with clear attribution
        
        opt Mutual Connection Requested
            Student->>Consent: Request 1:1 Connection
            Mentor->>Consent: Accept Connection
            Consent->>Student: 1:1 Messaging Channel Unlocked
        end
    end
```

---

## 5. Security, Privacy & Data Protection Architecture

1. **Role-Based Access Control (RBAC)**:
   - `Student`: Access own profile, roadmap, active skills, submissions, and approved network views.
   - `Professor`: Access verified expertise profile, authorized departmental student help requests.
   - `Mentor` (Senior): Access matched help requests, connection invitations, and advice portal.
   - `Admin`: System health, audit logs, user management, and roadmap master configuration.
2. **Consent-Driven Data Sharing**: Resumes, transcripts, and private chat sessions are strictly private. When generating a mentor help request, a minimal problem summary is displayed to the student for explicit approval before any data leaves the student's personal vault.
3. **Secure Evidence & Upload Storage**: Uploads (`.pdf`, `.png`, `.jpg`, `.txt`) are strictly checked for mime-types, sanitized of executable content, constrained to 10MB limits, and stored in a private directory inaccessible via direct public URLs.

