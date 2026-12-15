# 🚀 Rukie — Student-Centric Career Copilot (NIT Surathkal Hub)

> **"Powered by the Real Network — on small blockers it handles routine patterns instantly, and on big decisions it speaks ONLY from verified campus evidence or honestly connects you to the right senior."**

---

## 🌟 What Has Been Built

Rukie has been scaffolded and implemented end-to-end based on the 4-page product specification, anchored specifically for **NIT Surathkal (NITK) SDE Role**:

1. **Two-Tier AI Copilot (`core/strategic_advisor.py` & `core/classifier.py`)**:
   - **Tier 1 (Small Blockers)**: Instant pattern-level resolutions for Git merge conflicts, CORS errors in Express, C++ segmentation faults in tree traversals, and Docker bindings.
   - **Tier 2 (Strategic Choices)**: Ground-truth retrieval from verified NITK alumni journeys (Microsoft, Amazon, Oracle, Google). Every answer attributes the specific senior, their package, and proof of work.
   - **Honest Silence & Senior Escalation**: When network certainty is low, the AI never hallucinates. It declares what is known and surfaces a 1-click **Senior Connect** card to route to a verified mentor.

2. **Reality Check Engine (`core/reality_check.py`)**:
   - Real-time comparison between where the student is (e.g. Sem 3, 75 LeetCode, 1 project) vs median senior milestones at that exact stage (160 LeetCode, 2 projects).
   - Generates mathematically realistic advice and clear action items for on-campus drives.

3. **Adaptive Self-Healing Weekly Planner (`core/adaptive_planner.py`)**:
   - Distributes roadmap modules across the student's study availability (e.g. Mon-Fri 2h, Sat-Sun 4h).
   - **Self-Healing**: When days or tasks are missed, it recalculates the remaining workload and redistributes it across future slots without dumping overload onto tomorrow.

4. **Next To-Do Engine**:
   - Provides today's concrete milestone directly tied to senior success patterns.

5. **Company-Specific Mock Interviewer (`core/mock_interviewer.py`)**:
   - Simulates technical interviews for **Microsoft, Amazon, Oracle, and Google**.
   - Uses actual questions reported by NITK seniors.
   - Automatically grades the student's response against the senior rubric (Big-O, edge cases, modularity, think-aloud communication).

6. **Proof-of-Work Career Index (`core/career_index.py`)**:
   - Composite 1000-point index calculated across 4 pillars:
     - **Proof of Work (40%)**: Deployed apps, GitHub repos, LeetCode milestones, offer letters.
     - **Skill Coverage (25%)**: Verified vs required SDE core competencies.
     - **Journey Completion (20%)**: Progress on calibrated roadmap.
     - **Momentum (15%)**: Active days & week streaks.
   - Tiered verification: *Self-Reported (30%)*, *Artifact-Verified (80%)*, *Network-Verified (100%)*.

---

## 🏃 Quick Start (How to Run Locally)

```bash
# 1. Install dependencies (Flask, scikit-learn, etc. already present in environment)
pip install -r requirements.txt

# 2. Run the server
python app.py
```

Then open your browser at **`http://127.0.0.1:5000`** to interact with the full app.

To run the unit tests:
```bash
python tests/test_rukis_core.py
```

---

## 📂 Project Structure

```
c:\Users\bhanu\Downloads\Ruki\
├── app.py                             # Flask API & Web Application
├── requirements.txt                   # Dependencies
├── data/
│   ├── nitk_senior_journeys.json      # Verified NITK alumni paths (Microsoft, Amazon, Oracle, Google)
│   ├── nitk_company_interviews.json   # Actual questions & rubrics from NITK campus drives
│   ├── sde_roadmaps.json              # Calibrated roadmaps (Standard, Fast-track, Non-CS Pivot)
│   ├── small_blockers_faq.json        # Instant solution patterns for dev stuck points
│   ├── opportunities_calendar.json    # Smart reminders for internship openings & deadlines
│   └── DATA_COLLECTION_GUIDE.md       # Template for adding more senior profiles & interview debriefs
├── core/
│   ├── classifier.py                  # Triage Agent (Small Blocker vs Strategic Query)
│   ├── strategic_advisor.py           # Ground-Truth RAG & Honest Silence Escalation
│   ├── adaptive_planner.py            # Self-Healing Weekly Schedule Generator
│   ├── career_index.py                # Fair 4-Pillar Proof-of-Work Composite Index
│   ├── reality_check.py               # Gap Analyzer against seniors at the exact same semester
│   └── mock_interviewer.py            # Company Mock Interview Simulator
├── templates/
│   └── index.html                     # Mobile-first responsive app interface
└── tests/
    └── test_rukis_core.py             # Complete test suite for all engines
```

