# 📘 Rukie Platform — Complete User & Operations Manual
**AI-Powered Personalized Student Career Development, Roadmap & Mentorship Network**

---

## 📑 Table of Contents
1. [Platform Overview & Philosophy](#1-platform-overview--philosophy)
2. [User Roles & Access Levels](#2-user-roles--access-levels)
3. [Quick Start & Access](#3-quick-start--access)
4. [Step-by-Step Feature Walkthrough](#4-step-by-step-feature-walkthrough)
   - [4.1 Authentication & Profile Setup](#41-authentication--profile-setup)
   - [4.2 Intelligent Conversational Onboarding](#42-intelligent-conversational-onboarding)
   - [4.3 Resume Vault & Claim Auditor](#43-resume-vault--claim-auditor)
   - [4.4 Personalized Career Roadmap & Gap Radar](#44-personalized-career-roadmap--gap-radar)
   - [4.5 Dedicated Skill Learning Workspace](#45-dedicated-skill-learning-workspace)
   - [4.6 Ask Copilot & The 6-Step Escalation Workflow](#46-ask-copilot--the-6-step-escalation-workflow)
   - [4.7 Reality Check (Senior Benchmark Comparison)](#47-reality-check-senior-benchmark-comparison)
   - [4.8 Adaptive Self-Healing Weekly Planner](#48-adaptive-self-healing-weekly-planner)
   - [4.9 Company Mock Interview Simulator](#49-company-mock-interview-simulator)
   - [4.10 Career Index & Proof-of-Work Engine](#410-career-index--proof-of-work-engine)
   - [4.11 Senior Network Hub & Profiles](#411-senior-network-hub--profiles)
   - [4.12 Senior Mentor Hub (Mentor Portal)](#412-senior-mentor-hub-mentor-portal)
   - [4.13 Admin & Network Analytics Hub](#413-admin--network-analytics-hub)
5. [Everyday Student Workflows (Step-by-Step Guides)](#5-everyday-student-workflows-step-by-step-guides)
6. [Senior Mentor & Professor Workflows](#6-senior-mentor--professor-workflows)
7. [Frequently Asked Questions (FAQ) & System Rules](#7-frequently-asked-questions-faq--system-rules)
8. [Technical Architecture & Ground Truth Datasets](#8-technical-architecture--ground-truth-datasets)

---

## 1. Platform Overview & Philosophy

**Rukie** is an intelligent career development platform and student-professor-senior mentorship network. Unlike generic chat interfaces that invent generic study advice, Rukie acts as a **central career intelligence system** anchored strictly in authentic institutional data (NITK Surathkal alumni records, placement debriefs, and real compensation data).

### Core Operational Principles
1. **Zero Hallucination Guarantee**: Every career recommendation, salary figure, and interview tip is cited from real alumni records. If the platform does not have high-certainty data for a query, it declares **Honest Silence** and connects the student directly to a verified senior mentor.
2. **Proof-of-Work Over Self-Reporting**: You cannot "test out" of skills by clicking a checkbox. CareerIndex points are only awarded when students submit verifiable artifacts (GitHub repositories, live deployments, competitive programming profiles).
3. **Adaptive Continuity**: The AI mentor remembers your profile, milestones, weaknesses, and submitted artifacts across all future sessions.

---

## 2. User Roles & Access Levels

Rukie supports three interconnected user personas:

| Role | Target Audience | Primary Capabilities |
| :--- | :--- | :--- |
| **Student** | 1st to 4th Year Undergraduates | Complete conversational onboarding, audit resume, receive calibrated roadmaps, ask technical questions, run mock interviews, submit evidence artifacts, request senior help. |
| **Senior Mentor** | Placed Final-Year Students & Alumni | Review student code submissions, accept and answer help requests routed by the triage engine, review student project evidence. |
| **Professor / Admin** | Faculty, T&P Officers, Admins | Monitor aggregate skill distributions, view network health, track escalation resolution rates, audit student benchmarks. |

---

## 3. Quick Start & Access

### 🌐 Live Production URL
Access the platform instantly in any desktop or mobile browser:
👉 **[https://upbeat-benevolence-production-43bf.up.railway.app](https://upbeat-benevolence-production-43bf.up.railway.app)**

### 💻 Running Locally (Development Mode)
If running from source code on your local machine:
```bash
# 1. Clone repository and navigate to folder
cd c:\Users\bhanu\Downloads\Ruki

# 2. Install dependencies
pip install -r requirements.txt

# 3. Start local development server
python app.py
```
Open **`http://127.0.0.1:5000`** in your browser.

---

## 4. Step-by-Step Feature Walkthrough

### 4.1 Authentication & Profile Setup
- Click the **Sign In** button on the top right navigation header.
- **Login**: Enter your registered email and password.
- **Register**:
  1. Click the **Register** tab in the modal.
  2. Enter your Full Name (e.g. *Aditi Sharma*).
  3. Enter your Email (e.g. *aditi@nitk.edu*).
  4. Select your Role: `Student`, `Senior Mentor`, or `Professor`.
  5. Choose a secure password (minimum 6 characters).
- Upon signing in, a secure JWT session token is stored in your browser. Your personalized name capsule and Career Index trophy appear in the top navigation bar.

---

### 4.2 Intelligent Conversational Onboarding
*(Located under the **Onboarding** tab)*

Instead of asking you to fill out an exhaustive 30-field questionnaire, Rukie conducts a natural, adaptive mentor dialogue across **6 progressive stages**:

```
[1. Academic] ➔ [2. Technical Skills] ➔ [3. Career Ambitions] ➔ [4. Interests & Style] ➔ [5. Constraints] ➔ [6. Completed Profile]
```

#### How to Use It:
1. **Read the Mentor's Prompt**: The mentor will open by greeting you and asking about your college, department, and academic year.
2. **Reply Naturally**: Type your response into the bottom capsule input, or click any of the **Quick Answer Suggestion Chips** (e.g. *"NITK CSE 2nd Yr · 8.5 CGPA"*).
3. **Adaptive Flow**: As you type, the mentor assesses your answers, extracts key data points, and moves the milestone pill forward.
4. **Edit Profile Snapshot**:
   - Above the chat box, an active snapshot bar displays your current parsed profile: `College`, `Year`, `CGPA`, `Target Role`, `Skill Count`.
   - Click **Edit Profile** at any time to open the profile drawer and adjust fields manually (e.g., target companies like *Microsoft, Amazon, Google*).

---

### 4.3 Resume Vault & Claim Auditor
*(Located in the right column of the **Onboarding** tab)*

The Resume Vault allows you to upload an existing resume (PDF, TXT, or MD format). Rukie does not blindly trust everything in a resume—it audits claims against practical evidence.

#### How to Use It:
1. Click the **Resume Vault & Claim Auditor** dropzone (or drag and drop your `.pdf` file).
2. The AI parses your resume in real time and automatically:
   - Extracts your verified technical skills, education, and target roles.
   - Discovers project links (GitHub repos, live URLs, LinkedIn).
   - Audits for **unverified claims** (e.g., claims of "Expert in Machine Learning" without attached repository links or quantitative metrics).
3. Review the **Auditor Verification Alerts**:
   - 🟢 **Clean Profile**: All declared competencies align with evidence.
   - 🟡 **Medium Alert**: Declared skills lack project links or proof of work.
   - 🔴 **High Alert**: Unverifiable claims flagged for follow-up before roadmap finalization.

---

### 4.4 Personalized Career Roadmap & Gap Radar
*(Located under the **Roadmap** tab)*

Once your profile is set up, Rukie synthesizes a dynamic, prerequisite-ordered learning roadmap calibrated specifically to your graduation timeline and available weekly study hours.

#### Key Elements:
1. **Career Objective & Senior Benchmark Banner**:
   - Shows total estimated study hours (e.g. `~310 Total Hours`).
   - Cites an authentic senior who achieved this exact transition (e.g., *Arjun M., placed at Microsoft ₹43.5 LPA*).
2. **Diagnostic Gap Radar**:
   - **Missing Critical Skills** (marked in red): Essential skills required for SDE that you have not yet acquired (e.g., *Advanced Trees & Graphs, System Design*).
   - **Skills Needing Reinforcement** (marked in amber): Skills you know conceptually but lack verified project artifacts for.
3. **Milestone Learning Cards**:
   - Each card displays sequence number, title, difficulty, estimated study hours, and clear **Prerequisites**.
   - **Per-Milestone Senior Citations**: Cites authentic seniors who conquered that exact skill (e.g. *Sneha Rao for Dynamic Programming*, *Arjun M. for Operating Systems Concurrency*, *Pooja Hegde for Low-Level Design*). Includes a 1-click **Ask Help** button that routes straight to senior advice.
   - **Faculty Research Project Alignment**: On project and capstone milestones, Rukie recommends an active research project under a relevant NITK professor (e.g. *Dr. Mohit P. Tahiliani's eBPF Kernel Observability for Google/Microsoft*, *Dr. B. R. Chandavarkar's Raft Consensus Engine for Amazon*). Click **Pitch Project** to review and copy a tailored email proposal.
   - Expand any milestone to inspect the **Weekly Syllabus breakdown**.
   - Click **Recalibrate** or **Regenerate** if your weekly study bandwidth changes.

---

### 4.5 Dedicated Skill Learning Workspace
*(Triggered by clicking **"Start Learning"** or **"Open Workspace"** on any skill card)*

Every skill card opens a dedicated learning hub modal featuring three dedicated tabs:

#### 1. Overview & Syllabus Tab
- Displays target proficiency, estimated hours, and career relevance.
- Shows curated learning resources (official documentation, courses, articles).
- Outlines the multi-week breakdown with weekly deliverables.

#### 2. AI Learning Tutor Tab
- A skill-aware pedagogical tutor adapted to your current proficiency level.
- **Preset Action Chips**:
  - 💡 *Intuitive Explanation*: Generates a conceptual mental model.
  - 🏢 *Interview Questions*: Explains how top tech companies test this specific concept.
  - ⏱️ *Practice Challenge*: Gives a 25-minute timed coding problem.
  - 🐛 *Code Debugger*: Allows you to paste a C++, Python, or Java snippet to identify edge-case failures or off-by-one errors.

#### 3. Evidence Vault & Proof of Work Tab
- To complete a skill and earn CareerIndex points, you submit evidence:
  - Select artifact type: `GitHub Repository`, `Live Deployed Application`, `LeetCode Profile`, or `Certificate`.
  - Enter the artifact title and proof URL.
  - Click **Verify & Submit**. The system validates the submission and updates your verified points record.

---

### 4.6 Ask Copilot & The 6-Step Escalation Workflow
*(Located under the **Ask Copilot** tab)*

The central AI intelligence that assists you with both code bugs and big career decisions.

```
Step 1: Routine Blocker Detection ➔ Instant Pattern Solution (CORS, Git, Segfaults)
Step 2: Strategic Inquiries ➔ Ground-truth retrieval from NITK senior debriefs
Step 3: Low Automated Certainty ➔ Honest Silence Declaration
Step 4: Explainable Matching ➔ Match with verified Senior Mentor & Formulate Request
Step 5: Student Consent Gate ➔ Review formulated request & approve dispatch
Step 6: Senior Mentor Hub ➔ Senior reviews, answers, and resolves the request
```

#### How to Use It:
- **Small Technical Stuck-Points**: Type questions like `"Fix CORS error in Express + React"` or `"C++ segmentation fault in BST delete node"`. You receive an immediate code solution pattern.
- **Strategic Career Queries**: Type questions like `"How to crack Microsoft SDE at NITK?"` or `"Mechanical to SDE pivot strategy"`. You receive real quotes, study schedules, and interview round breakdowns from seniors who did it.
- **Subjective Dilemmas (Honest Silence)**: Try typing `"Should I take a PPO or sit for Google campus drive?"` or `"Quantum computing vs full-stack for startups?"`.
  - The AI declares: *"We do not have high-certainty automated data for this specific inquiry. To prevent misinformation, we have matched you to a verified campus senior."*
  - It shows an **Explainable Match Rationale** (why this senior was chosen).
  - It drafts a structured request.
  - You click **Approve & Dispatch** to route it directly to the senior mentor's portal!

---

### 4.7 Reality Check (Senior Benchmark Comparison)
*(Located under the **Reality Check** tab)*

The Reality Check engine compares your current metrics against the median benchmarks of NITK seniors who secured offers at your target companies:

- **LeetCode Count**: Your problems solved vs. senior median at this exact semester.
- **Project Portfolios**: Production-deployed applications vs. senior median.
- **CGPA Benchmark**: Target role cutoff thresholds.
- **Actionable Gap Analysis**: Highlights the single highest-ROI activity you should focus on this month to close the gap.

---

### 4.8 Adaptive Self-Healing Weekly Planner
*(Located under the **Planner** tab)*

A dynamic study schedule that automatically adjusts when life gets in the way:
- **Day-by-Day Grid**: Shows scheduled tasks for each day (Monday through Sunday) with allocated study hours.
- **Current Day Indicator**: Today's active card is highlighted with an Apple Blue glowing dot.
- **✨ Self-Heal Feature**:
  - If you fall behind or miss study sessions during midterms, simply click **Self-Heal**.
  - The engine redistributes remaining milestone hours evenly across upcoming days **without dumping impossible workloads onto tomorrow**.

---

### 4.9 Company Mock Interview Simulator
*(Located under the **Mock Interview** tab)*

Practice technical interviews calibrated to real past rounds at top campus recruiters:
1. Select a company from the dropdown:
   - **Microsoft**: DSA, System Design, OOP principles, binary trees.
   - **Amazon**: Leadership Principles, DSA, concurrency, graphs.
   - **Google**: Graph algorithms, dynamic programming, mathematical edge cases.
   - **Oracle**: Database internals, SQL optimization, core data structures.
2. Read the interview prompt and question description.
3. Type your solution or approach into the code/text area.
4. Click **Submit for Evaluation**.
5. The automated evaluation engine scores your response against the authentic senior grading rubric (Big-O analysis, boundary conditions, modular architecture) and returns instant feedback.

---

### 4.10 Career Index & Proof-of-Work Engine
*(Located under the **Career Index** tab and header trophy)*

Your composite readiness score (0 to 1000 points) composed of four weighted pillars:

```
┌────────────────────────────────────────────────────────┐
│               CAREER INDEX COMPOSITION                 │
├──────────────────────────┬─────────────────────────────┤
│ 1. Proof of Work (40%)   │ Deployed apps, GitHub repos │
│ 2. Skill Coverage (25%)  │ SDE core competencies       │
│ 3. Journey Progress (20%)│ Roadmap milestone progress  │
│ 4. Momentum (15%)        │ Active streaks & consistency│
└──────────────────────────┴─────────────────────────────┘
```

#### Verification Tiers:
- **Self-Reported**: 30% point weight (unverified claims).
- **Artifact-Verified**: 80% point weight (valid GitHub link or deployed application).
- **Network-Verified**: 100% point weight (peer/senior endorsement or placement verification).

---

### 4.11 Campus Knowledge Network (Seniors & Faculty Research Hub)
*(Located under the **Seniors** tab)*

Explore verified career trajectories of past graduates and company-targeted faculty research opportunities:
1. **Senior Mentors View (23 Alumni Verified)**:
   - Search bar: Filter alumni instantly by company, specific technical domain (*DP, OS, Raft, LLD*), or name.
   - Browse cards showing name, department, placed company, compensation package (LPA), and core verified achievements.
   - Read verbatim quotes and debriefs.
   - Click **Ask Advice** on any senior card to pre-populate an inquiry in Ask Copilot.
2. **Faculty Research & Projects View (8 Professors)**:
   - Filter by target company (*Google, Microsoft, Amazon, Oracle, DE Shaw, Sprinklr, Uber, Goldman Sachs, Cisco*).
   - View professor lab details, office location, and office hours.
   - Inspect active project offerings with required skills, target companies, deliverables, and **Why Companies Value This** analysis.
   - Click **Pitch Project** to open the interactive pitch proposal modal, generate an authentic email draft, copy it, or open it directly in your mail client.

---

### 4.12 Senior Mentor Hub (Mentor Portal)
*(Located under the **Mentor Portal** tab)*

The dedicated interface for senior mentors and alumni:
1. **Viewing Selector**: Choose your mentor profile (e.g. *Arjun M. at Microsoft*, *Pooja Hegde at Amazon*, *Sneha Rao at Google*).
2. **Review Routed Help Requests**: View questions escalated from juniors via the 6-step triage engine.
3. **Inspect Submissions**: Read the junior student's formulated question, attached code snippet, and academic context.
4. **Respond & Resolve**: Type your guidance or advice and click **Submit Response** to mark the inquiry resolved.

---

### 4.13 Admin & Network Analytics Hub
*(Located under the **Admin Analytics** tab)*

The central administrative dashboard for faculty and placement administrators:
- **Total Network Nodes**: Total registered alumni and student profiles.
- **Verified Skills**: Number of skills backed by submitted artifacts.
- **Active Help Requests**: Triage requests currently pending or resolved.
- **Resolution Rate**: Percentage of student dilemmas successfully answered by mentors.
- **Audit Logs**: View real-time ground truth verification records.

---

## 5. Everyday Student Workflows (Step-by-Step Guides)

### Scenario A: Your First Day on Rukie (10 Minutes)
1. **Sign In**: Register an account with your university email.
2. **Complete Onboarding**: Answer the AI mentor's questions in the Onboarding tab.
3. **Upload Resume**: Drop your resume in the Vault to audit existing claims.
4. **Generate Roadmap**: Switch to the **Roadmap** tab to view your personalized milestone sequence.
5. **Start First Skill**: Click **Start Learning** on the first recommended milestone to open the workspace.

### Scenario B: Stuck on a Code Bug or Framework Error
1. Navigate to **Ask Copilot**.
2. Type your exact error message (e.g., *"CORS error when calling Flask API from React frontend"*).
3. Receive the root-cause diagnosis, copy the verified code fix, and resume building.

### Scenario C: Facing a Hard Career Decision
1. In **Ask Copilot**, ask your dilemma (e.g., *"Should I accept a 12 LPA PPO now or prepare for Tier-1 companies in August?"*).
2. The triage engine recognizes the dilemma, invokes **Honest Silence**, and matches you with a senior who faced the exact same situation.
3. Review the formulated message and click **Approve & Dispatch**.
4. Check back in the **Ask Copilot** tab for the mentor's personal debrief.

### Scenario D: Submitting a Finished Project to Level Up
1. Open the **Roadmap** tab and find your completed skill milestone.
2. Click **Open Workspace** ➔ Select the **Evidence Vault** tab.
3. Choose `GitHub Repository` or `Deployed Application`, enter your URL, and click **Verify & Submit**.
4. Watch your **Career Index** score increase immediately in the header!

### Scenario E: Getting Back on Track After Exams
1. Open the **Planner** tab.
2. Click the **✨ Self-Heal** button at the top right.
3. The planner automatically redistributes missed hours smoothly across your upcoming available days.

### Scenario F: Preparing for a Target Company & Pitching a Professor Project
*(User Scenario 1: Target Company Placement & Relevant Research Project)*
1. Set your target company during onboarding or in your profile (e.g. *Google*, *Microsoft*, *Amazon*, *Oracle*, *DE Shaw*).
2. Open the **Roadmap** tab:
   - Notice that your milestones are ordered specifically according to what your target company tests hardest (e.g., *OS Concurrency & Trees for Microsoft*, *Graphs & DP for Google*, *LLD & Microservices for Amazon*).
   - Scroll to the Capstone Project milestone: view the **Faculty Research Project Alignment** card recommended for your target company.
3. Alternatively, switch to the **Seniors** tab ➔ Click **Faculty Projects (8)**:
   - Filter by your target company using the dropdown.
   - Review professors, lab details, and active project offerings.
4. Click **Pitch Project** on any relevant project card:
   - Rukie generates a professional email proposal pre-filled with your name, semester, CGPA, target company ambition, and project deliverables.
   - Click **Copy Draft** or **Send via Email** to reach out directly to the professor during their office hours.

### Scenario G: Stuck on a Specific Technical Domain & Connecting to Seniors
*(User Scenario 2: Problem-Based Senior Connection)*
1. If you are struggling with a specific subject (e.g. *Dynamic Programming*, *Low-Level Design*, *OS Concurrency*, *Graph Algorithms*):
   - **From Roadmap**: Find the relevant milestone and click **Ask Help** on any of the senior chips tagged for that milestone.
   - **From Copilot**: In the **Ask Copilot** tab, type your problem (e.g. *"I am struggling with Dynamic Programming state transitions and memoization"* or *"How to solve LLD parking lot"*).
2. The triage engine detects your technical problem domain and matches you with a verified senior who conquered that exact area (e.g., *Sneha Rao at Google for DP*, *Pooja Hegde at Amazon for LLD*, *Arjun M. at Microsoft for OS*).
3. Review the formulated request and click **Approve & Dispatch**.
4. The senior receives the routed request in their **Senior Mentor Hub** and posts actionable advice with preparation milestones and interview tips.

---

## 6. Senior Mentor & Professor Workflows

### For Senior Mentors:
1. Log in with your mentor account and switch to the **Mentor Portal** tab.
2. Select your name in the **Viewing As** dropdown.
3. Review pending requests from juniors matching your company, tech stack, and branch.
4. Enter your answer and tips. Your responses appear directly in the junior's Copilot dashboard.

### For Professors & Administrators:
1. Switch to the **Admin Analytics** tab.
2. Review real-time metrics: active nodes, skill distribution, and escalation resolution rates.
3. Use the audit logs to verify that no inaccurate career advice is circulating across the campus network.

---

## 7. Frequently Asked Questions (FAQ) & System Rules

#### Q: How does Rukie prevent hallucinated advice?
**A:** Rukie's AI engines (`ProblemTriageEngine`, `StrategicAdvisor`) use a strict ground-truth threshold. If an inquiry cannot be answered with high certainty from verified alumni debriefs, the system is forbidden from guessing. It executes **Honest Silence** and escalates to a human mentor.

#### Q: Can I manually edit my profile if the AI misinterprets something?
**A:** Yes! Click the **Edit Profile** button on the snapshot banner in the Onboarding tab to modify your CGPA, year, branch, or target companies at any time.

#### Q: Why hasn't my Career Index increased after reading a tutorial?
**A:** Rukie values *Proof of Work*. Simply reading resources does not grant points. To increase your score, submit verifiable proof (code repo, live link, or competitive profile) in the **Evidence Vault** tab of that skill.

#### Q: Does the Self-Healing Planner overload my weekends?
**A:** No. The algorithm respects your daily study bandwidth constraints (e.g., max 2.5 hours on weekdays and 4 hours on weekends) and rebalances over a multi-week horizon.

---

## 8. Technical Architecture & Ground Truth Datasets

For technical teams maintaining or deploying the platform:

| Component | Technology | Primary Function |
| :--- | :--- | :--- |
| **Backend API** | Python / Flask | REST API endpoints for auth, onboarding, roadmaps, triage, and planner. |
| **Database** | SQLite (`data/rukie.db`) | Relational storage for users, profiles, roadmaps, milestones, skills, evidence, network nodes, and help requests. |
| **AI Triage & RAG** | Scikit-Learn / TF-IDF Vectorizer | Fast similarity matching against senior journey vectors with strict confidence gating. |
| **Frontend UI** | HTML5 / CSS3 / Vanilla JS | Apple-inspired dark mode UI with responsive design, glassmorphism, and zero heavy framework dependencies. |
| **Cloud Hosting** | Railway | Continuous deployment from source with Dockerized Python container. |

### Core Data Repositories:
- `data/nitk_senior_journeys.json`: 23 authentic senior career paths, salary packages, and verified interview debriefs.
- `data/nitk_company_interviews.json`: Authentic questions and rubrics from on-campus drives at Microsoft, Amazon, Google, and Oracle.
- `data/sde_roadmaps.json`: Standard, fast-track, and non-CS to SDE transition roadmaps.

---

*Manual Version: 2.4.0 — Certified for NIT Surathkal Campus Hub & Production Deployment.*

