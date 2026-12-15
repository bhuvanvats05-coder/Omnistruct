# 📋 Rukie Data Collection Guide: How You Can Help

To make **Rukie** the most authentic career copilot for **NIT Surathkal**, we expand the dataset using real inputs from seniors, alumni, and placement debriefs. Here is where we need data and how you can easily contribute.

---

## 1. Senior Journeys & Profiles (`data/nitk_senior_journeys.json`)

Whenever you speak to an placed senior (or collect from alumni/placement WhatsApp groups), here is the simple format to capture:

```json
{
  "name": "Senior Name (or Initials)",
  "college": "NIT Surathkal",
  "branch": "CSE / IT / ECE / Mech / Chem",
  "batch": 2024,
  "placed_company": "Microsoft / Amazon / Google / Oracle / Uber",
  "role": "SDE-1",
  "package_lpa": 45.0,
  "cgpa": 8.7,
  "quote": "One key piece of advice for juniors...",
  "milestones": [
    {
      "semester": 3,
      "stage": "2nd Year - Sem 3",
      "focus": "DSA Basics + Trees",
      "tasks": ["Solved 150 LeetCode problems", "Built first React + Node app"],
      "leetcode_count": 150
    },
    {
      "semester": 5,
      "stage": "3rd Year - Sem 5",
      "focus": "Internship Drives",
      "tasks": ["Cleared OA", "Interviewed on OS paging and B-Trees"],
      "leetcode_count": 320
    }
  ],
  "top_resources": [
    {"name": "Striver SDE Sheet", "link": "https://takeuforward.org"}
  ]
}
```

* **Where you can find this**:
  - Ask placed seniors in your branch 3 questions: *"What was your LeetCode count in 3rd sem?"*, *"What were the top 2 projects on your resume?"*, and *"What core CS subjects were asked in your interview?"*
  - Placement cell brochures and senior exit debriefs.

---

## 2. Company-Specific Interview Experiences (`data/nitk_company_interviews.json`)

This directly feeds the **AI Mock Interviewer** and **Company Advice**.

```json
{
  "company": "Wells Fargo / Cisco / Atlassian",
  "role": "Software Engineer",
  "campus": "NIT Surathkal",
  "batch": 2024,
  "eligibility": "CSE, IT, ECE (CGPA >= 7.0)",
  "actual_questions": [
    {
      "round": "Technical Round 1",
      "question": "Exact question asked (e.g. Reverse a Linked List in groups of K, or Explain ACID transactions)",
      "difficulty": "Medium",
      "senior_tip": "What did the interviewer care about? (e.g. Time complexity, thread safety, clean code)"
    }
  ]
}
```

* **Where you can find this**:
  - Almost every batch at NITK maintains an **Interview Debrief Document** (Google Doc or Notion) immediately after placement season in August–October.
  - You can share snippets or paste those raw debriefs here; the system can easily ingest them!

---

## 3. Upcoming Opportunities & Deadlines (`data/opportunities_calendar.json`)

Feeds the **Smart Reminders**:
- Company Name & Role
- Opening Date & Application Deadline
- Eligibility Criteria (branches, minimum CGPA)
- Apply URL
- *"What actually helps for this one"* (e.g., *Amazon focuses on LPs; Microsoft tests OS virtual memory*).

---

## 4. How to Submit New Data
- You can directly edit the corresponding JSON files in `data/`, or simply **paste text, resumes, or interview notes directly into our chat**, and I will parse and structure them into verified network data automatically!

