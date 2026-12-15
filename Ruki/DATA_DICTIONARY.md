# 📖 DATA DICTIONARY & SCHEMA SPECIFICATION

This document establishes the relational data model, validation rules, field constraints, and mapping for the **AI-Powered Student Career Development & Mentorship Platform**.

---

## 1. Relational Entity Specifications

### 1.1 `users`
Core identity table supporting authentication and role-based access control.

| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | INTEGER | PRIMARY KEY AUTOINCREMENT | Unique user identifier |
| `email` | TEXT | UNIQUE NOT NULL | Institutional or personal login email |
| `password_hash` | TEXT | NOT NULL | Werkzeug/Argon2 salted hash |
| `full_name` | TEXT | NOT NULL | User's full display name |
| `role` | TEXT | NOT NULL DEFAULT 'student' | `student`, `professor`, `mentor`, `admin` |
| `is_active` | BOOLEAN | DEFAULT 1 | Account active flag |
| `created_at` | DATETIME | DEFAULT CURRENT_TIMESTAMP | Registration timestamp |
| `last_login` | DATETIME | NULL | Timestamp of last authenticated session |

---

### 1.2 `student_profiles`
Detailed academic, aspirational, and diagnostic profile for each student.

| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | INTEGER | PRIMARY KEY AUTOINCREMENT | Profile record ID |
| `user_id` | INTEGER | UNIQUE NOT NULL, FK(`users.id`) | Owning student user ID |
| `college` | TEXT | NOT NULL DEFAULT 'NIT Surathkal' | College or university |
| `department` | TEXT | NOT NULL | Department / branch (e.g., CSE, IT, ECE) |
| `current_year` | INTEGER | NOT NULL | Academic year (1, 2, 3, 4) |
| `current_semester` | INTEGER | NOT NULL | Current semester (1 to 8) |
| `cgpa` | REAL | NULL | Cumulative Grade Point Average |
| `dream_role` | TEXT | NOT NULL DEFAULT 'SDE' | Target career archetype |
| `target_companies`| TEXT | NULL | JSON array of target dream companies |
| `interests` | TEXT | NULL | JSON array of technical/academic interests |
| `dislikes` | TEXT | NULL | JSON array of avoided topics/domains |
| `constraints_json`| TEXT | NULL | JSON object: daily study hours, upcoming exams |
| `weekly_hours` | TEXT | NULL | JSON object: `{"Monday": 2.0, "Tuesday": 2.0, ...}` |
| `onboarding_state`| TEXT | NOT NULL DEFAULT 'unstarted' | `unstarted`, `in_progress`, `completed` |
| `created_at` | DATETIME | DEFAULT CURRENT_TIMESTAMP | Profile creation timestamp |
| `updated_at` | DATETIME | DEFAULT CURRENT_TIMESTAMP | Last modification timestamp |

---

### 1.3 `resumes`
Uploaded resume storage, structured entity extraction, and integrity audit flags.

| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | INTEGER | PRIMARY KEY AUTOINCREMENT | Resume record ID |
| `student_id` | INTEGER | NOT NULL, FK(`users.id`) | Student who uploaded the resume |
| `filename` | TEXT | NOT NULL | Sanitized stored filename on disk |
| `original_name`| TEXT | NOT NULL | User's original file name |
| `file_path` | TEXT | NOT NULL | Absolute path in secure vault |
| `file_size` | INTEGER | NOT NULL | File size in bytes (max 10MB) |
| `mime_type` | TEXT | NOT NULL | `application/pdf`, `text/plain`, etc. |
| `extracted_text`| TEXT | NULL | Raw plain text parsed from resume |
| `parsed_skills` | TEXT | NULL | JSON array of extracted technical skills |
| `parsed_projects`| TEXT | NULL | JSON array of extracted project records |
| `parsed_experience`| TEXT | NULL | JSON array of internships and roles |
| `audit_flags` | TEXT | NULL | JSON array of claims needing practical evidence |
| `uploaded_at` | DATETIME | DEFAULT CURRENT_TIMESTAMP | Upload timestamp |

---

### 1.4 `skills`
Master catalog of technical, foundational, and domain-specific competencies.

| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | TEXT | PRIMARY KEY | Slug (e.g., `skill-trees-graphs`, `skill-dbms-sql`) |
| `name` | TEXT | NOT NULL | Display name |
| `category` | TEXT | NOT NULL | `DSA`, `Core CS`, `System Design`, `Dev`, `AI/ML` |
| `description` | TEXT | NOT NULL | Overview of what this skill encompasses |
| `why_it_matters`| TEXT | NOT NULL | Career relevance & recruiter perspective |
| `prerequisites` | TEXT | NULL | JSON array of prerequisite skill IDs |
| `estimated_hours`| INTEGER | NOT NULL DEFAULT 30 | Standard estimated study hours |
| `standard_syllabus`| TEXT | NULL | JSON array of 4-week default milestone syllabus |

---

### 1.5 `roadmaps` & `roadmap_milestones`
Dynamic, personalized learning paths generated per student.

| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | INTEGER | PRIMARY KEY AUTOINCREMENT | Roadmap ID |
| `student_id` | INTEGER | NOT NULL, FK(`users.id`) | Student owner |
| `title` | TEXT | NOT NULL | E.g. "Personalized SDE Roadmap (NITK Sprint)" |
| `target_role` | TEXT | NOT NULL | Target job role |
| `total_hours` | REAL | NOT NULL | Total pending + completed workload hours |
| `status` | TEXT | NOT NULL DEFAULT 'active' | `active`, `completed`, `recalibrated` |
| `created_at` | DATETIME | DEFAULT CURRENT_TIMESTAMP | Creation timestamp |

**`roadmap_milestones` (Table)**:
- `id` (INTEGER PK)
- `roadmap_id` (FK `roadmaps.id`)
- `skill_id` (FK `skills.id`)
- `sequence_order` (INTEGER)
- `phase_name` (TEXT: e.g. "Phase 1: Foundations")
- `weekly_breakdown_json` (TEXT: Weekly topics, exercises, completion criteria)
- `status` (TEXT: `not_started`, `in_progress`, `submitted`, `verified`, `needs_improvement`)
- `current_progress_pct` (INTEGER: 0 to 100)
- `completed_at` (DATETIME NULL)

---

### 1.6 `evidence_submissions`
Uploaded artifacts, certificates, GitHub repos, and assessment scores.

| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | INTEGER | PRIMARY KEY AUTOINCREMENT | Submission record ID |
| `student_id` | INTEGER | NOT NULL, FK(`users.id`) | Student who owns the evidence |
| `milestone_id` | INTEGER | NULL, FK(`roadmap_milestones.id`) | Associated roadmap step |
| `skill_id` | TEXT | NOT NULL, FK(`skills.id`) | Competency demonstrated |
| `title` | TEXT | NOT NULL | Submission title |
| `evidence_type` | TEXT | NOT NULL | `github_repo`, `deployed_url`, `coursera_cert`, `quiz_score`, `project_report` |
| `proof_url` | TEXT | NULL | Public external URL (GitHub, live deployment) |
| `file_path` | TEXT | NULL | Secure local file path for certificates/PDFs |
| `score_reported`| REAL | NULL | Numerical grade or assessment score |
| `verification_tier`| TEXT | NOT NULL DEFAULT 'self_reported' | `self_reported` (0.3), `artifact_verified` (0.8), `network_verified` (1.0) |
| `reviewed_by` | INTEGER | NULL, FK(`users.id`) | Mentor or professor who verified |
| `review_notes` | TEXT | NULL | Evaluator comments |
| `submitted_at` | DATETIME | DEFAULT CURRENT_TIMESTAMP | Submission timestamp |

---

### 1.7 `career_index_history`
Transparent, versioned score log for historical progression graphs.

| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | INTEGER | PRIMARY KEY AUTOINCREMENT | Snapshot ID |
| `student_id` | INTEGER | NOT NULL, FK(`users.id`) | Student owner |
| `overall_score`| INTEGER | NOT NULL | 0 to 100 (or 0 to 1000) composite score |
| `role_aligned_score` | REAL | NOT NULL | Role-aligned skill proficiency component |
| `verified_assessment_score` | REAL | NOT NULL | Verified assessments & proofs component |
| `project_application_score` | REAL | NOT NULL | Practical application & repo component |
| `learning_consistency_score`| REAL | NOT NULL | Weekly streak & momentum component |
| `mentorship_collab_score` | REAL | NOT NULL | Collaboration & network activity component |
| `evidence_confidence` | REAL | NOT NULL | 0.0 to 1.0 confidence indicator |
| `change_reason`| TEXT | NOT NULL | Auditable explanation for score change |
| `recorded_at` | DATETIME | DEFAULT CURRENT_TIMESTAMP | Snapshot timestamp |

---

### 1.8 `network_nodes` & `network_edges`
Graph-based representation of seniors, alumni, professors, and peer mentors.

| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | TEXT | PRIMARY KEY | E.g. `node-sr-01`, `node-prof-05` |
| `user_id` | INTEGER | NULL, FK(`users.id`) | Linked registered user account if active |
| `entity_type` | TEXT | NOT NULL | `senior_alumni`, `professor`, `peer_mentor` |
| `name` | TEXT | NOT NULL | Display name |
| `department` | TEXT | NOT NULL | Department / Branch |
| `current_role` | TEXT | NOT NULL | E.g. "SDE-1 @ Microsoft", "Assistant Professor" |
| `company_or_lab`| TEXT | NOT NULL | Current placement company or research lab |
| `package_lpa` | REAL | NULL | Compensation package if senior alumni |
| `expertise_json`| TEXT | NOT NULL | JSON array of verified technical skills |
| `quote` | TEXT | NULL | Placement advice or research statement |
| `verified_badge`| BOOLEAN | DEFAULT 1 | Whether profile is campus-verified |

**`network_edges` (Table)**:
- `id` (INTEGER PK)
- `source_node_id` (FK `network_nodes.id`)
- `target_node_id` (FK `network_nodes.id` or Student user ID)
- `relationship_type` (TEXT: `mentor_of`, `alumni_from`, `researches_with`, `collaborated_on`)
- `weight` (REAL DEFAULT 1.0)
- `created_at` (DATETIME)

---

### 1.9 `help_requests` & `mentor_responses`
Consent-gated problem escalation and mentorship interaction pipeline.

| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | INTEGER | PRIMARY KEY AUTOINCREMENT | Help request ID |
| `student_id` | INTEGER | NOT NULL, FK(`users.id`) | Student requesting help |
| `skill_id` | TEXT | NOT NULL, FK(`skills.id`) | Problem topic / skill |
| `problem_summary`| TEXT | NOT NULL | Diagnostic explanation of the stuck-point |
| `tried_solutions`| TEXT | NOT NULL | What the student already attempted |
| `matched_node_id`| TEXT | NOT NULL, FK(`network_nodes.id`)| Matched senior or professor |
| `match_rationale`| TEXT | NOT NULL | Explainable reason why this person was selected |
| `consent_granted`| BOOLEAN | NOT NULL DEFAULT 0 | Mandatory student consent gate |
| `status` | TEXT | NOT NULL DEFAULT 'draft' | `draft`, `submitted`, `responded`, `connected`, `resolved` |
| `created_at` | DATETIME | DEFAULT CURRENT_TIMESTAMP | Submission timestamp |

**`mentor_responses` (Table)**:
- `id` (INTEGER PK)
- `help_request_id` (FK `help_requests.id`)
- `responder_node_id` (FK `network_nodes.id`)
- `advice_text` (TEXT NOT NULL)
- `recommended_links` (TEXT NULL JSON)
- `responded_at` (DATETIME DEFAULT CURRENT_TIMESTAMP)

---

## 2. Dataset to Internal Schema Mapping

| External Dataset Field | Source File | Mapped Internal Entity & Column |
| :--- | :--- | :--- |
| `name`, `college`, `branch` | `nitk_senior_journeys.json` | `network_nodes.name`, `department`, `affiliation` |
| `placed_company`, `role`, `package_lpa`| `nitk_senior_journeys.json` | `network_nodes.company_or_lab`, `current_role`, `package_lpa` |
| `quote` | `nitk_senior_journeys.json` | `network_nodes.quote` |
| `milestones[].tasks` | `nitk_senior_journeys.json` | `skills.name`, `roadmap_milestones.weekly_breakdown_json` |
| `verified_artifacts` | `nitk_senior_journeys.json` | `network_nodes.verified_artifacts_json` |
| `Job Profile`, `Selection Procedure` | `iris_reviews_full.json` | `nitk_company_interviews.json`, `network_nodes` |
| `Your Way of Preparation`, `Advice` | `iris_reviews_full.json` | `learning_resources`, `network_nodes.quote` |
| `actual_questions` | `nitk_company_interviews.json` | `company_questions` (Mock interview pool) |
| `phases[].modules` | `sde_roadmaps.json` | `skills`, `roadmap_milestones` |

