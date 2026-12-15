import re
import json
from core.db.models import StudentProfileDAO
from core.ai.resume_parser import KNOWN_SKILLS, match_skill_in_text

ONBOARDING_STAGES = [
    "ACADEMIC",
    "TECHNICAL_SKILLS",
    "CAREER_AMBITIONS",
    "INTERESTS_AND_PREFERENCES",
    "PRACTICAL_CONSTRAINTS",
    "COMPLETED"
]

class OnboardingAgent:
    """
    Intelligent conversational onboarding agent.
    Acts as an experienced mentor assessing a student's background, skills,
    aspirations, and constraints without boring static forms.
    """

    # In-memory session tracking for active onboarding conversations: student_id -> session_state
    _sessions = {}

    @classmethod
    def get_session(cls, student_id):
        if student_id not in cls._sessions:
            # Check if profile already exists in DB
            profile = StudentProfileDAO.get_by_user_id(student_id)
            onboarding_state = profile.get("onboarding_state", "unstarted") if profile else "unstarted"

            initial_stage = "COMPLETED" if onboarding_state == "completed" else "ACADEMIC"
            cls._sessions[student_id] = {
                "current_stage": initial_stage,
                "history": [],
                "extracted": {
                    "college": profile.get("college", "NIT Surathkal") if profile else "NIT Surathkal",
                    "department": profile.get("department", "Computer Science and Engineering") if profile else "Computer Science and Engineering",
                    "current_year": profile.get("current_year", 2) if profile else 2,
                    "current_semester": profile.get("current_semester", 3) if profile else 3,
                    "cgpa": profile.get("cgpa") if profile else None,
                    "dream_role": profile.get("dream_role", "SDE") if profile else "SDE",
                    "target_companies": profile.get("target_companies", ["Microsoft", "Amazon", "Google"]) if profile else ["Microsoft", "Amazon", "Google"],
                    "skills": [],
                    "interests": profile.get("interests", ["DSA", "Web Development"]) if profile else ["DSA", "Web Development"],
                    "dislikes": profile.get("dislikes", []) if profile else [],
                    "weekly_hours": profile.get("weekly_hours", {
                        "Monday": 2.5, "Tuesday": 2.0, "Wednesday": 2.5,
                        "Thursday": 2.0, "Friday": 3.0, "Saturday": 4.0, "Sunday": 4.0
                    }) if profile else {},
                    "constraints_json": profile.get("constraints_json", {"exam_period": False, "daily_max_hours": 4}) if profile else {}
                }
            }
        return cls._sessions[student_id]

    @classmethod
    def incorporate_resume_data(cls, student_id, parsed_resume):
        """Pre-populate onboarding session and profile with extracted resume data."""
        session = cls.get_session(student_id)
        ext = session["extracted"]

        edu = parsed_resume.get("education", {})
        if edu.get("college") and edu.get("college") != "University / Institute":
            ext["college"] = edu["college"]
        if edu.get("branch"):
            ext["department"] = edu["branch"]
        if edu.get("cgpa"):
            ext["cgpa"] = edu["cgpa"]
        if edu.get("graduation_year"):
            # Estimate year from graduation year (e.g. 2026 grad in 2024 -> year 3)
            current_calendar_year = 2026
            diff = edu["graduation_year"] - current_calendar_year
            ext["current_year"] = max(1, min(4, 4 - max(0, diff)))
            ext["current_semester"] = ext["current_year"] * 2 - 1

        skills = parsed_resume.get("skills", [])
        if skills:
            ext["skills"] = list(set(ext.get("skills", []) + skills))

        # Check if we should advance stage if academic & skills are already populated
        if ext.get("skills") and ext.get("cgpa"):
            session["current_stage"] = "CAREER_AMBITIONS"

        # Update profile in database
        StudentProfileDAO.update(
            user_id=student_id,
            college=ext["college"],
            department=ext["department"],
            current_year=ext["current_year"],
            current_semester=ext["current_semester"],
            cgpa=ext["cgpa"],
            interests=ext["skills"][:5]
        )

        return session

    @classmethod
    def process_message(cls, student_id, message, student_name="Student"):
        """Process incoming student message, extract entities, advance state, and respond."""
        session = cls.get_session(student_id)
        stage = session["current_stage"]
        ext = session["extracted"]

        message_clean = message.strip()
        session["history"].append({"sender": "student", "text": message_clean})

        # Multi-intent extraction: scan user message for any entities across all domains
        cls._extract_entities_from_text(message_clean, ext, stage=stage)

        reply = ""
        is_complete = False

        if stage == "ACADEMIC":
            # If user provided academic info or message was just sent
            if ext.get("current_year") or ext.get("cgpa") or len(session["history"]) > 1:
                session["current_stage"] = "TECHNICAL_SKILLS"
                reply = (
                    f"Great to meet you, {student_name}! I have noted your academic background at "
                    f"**{ext['college']}** ({ext['department']}, Year {ext['current_year']}"
                    + (f", CGPA: {ext['cgpa']}" if ext['cgpa'] else "") + ").\n\n"
                    "Now let's look at your hands-on coding foundation:\n"
                    "- What programming languages do you code in comfortably (e.g. C++, Java, Python, Go)?\n"
                    "- Have you worked with frameworks, databases (like SQL/PostgreSQL), or developer tools like Git & Docker?\n"
                    "- How would you rate your current proficiency in solving data structures & algorithm problems?"
                )
            else:
                reply = (
                    f"Welcome to Rukie, {student_name}! I'm your dedicated career mentor.\n\n"
                    "Instead of filling out a tedious 30-field form, let's talk through your background and goals so I can tailor everything to your exact situation.\n\n"
                    "To start, which college and department are you in, which academic year are you currently studying, and what's your current CGPA or coursework standing?"
                )

        elif stage == "TECHNICAL_SKILLS":
            if ext.get("skills") or len(session["history"]) >= 3:
                session["current_stage"] = "CAREER_AMBITIONS"
                detected_skills = ", ".join(ext.get("skills", [])[:5]) or "programming fundamentals"
                reply = (
                    f"Solid baseline! I've cataloged your experience with **{detected_skills}**.\n\n"
                    "Next, let's establish your target career goals:\n"
                    "- What specific job role are you targeting (e.g., SDE-1, Backend Engineer, Full-Stack, Machine Learning, Systems)?\n"
                    "- Do you have dream target companies (e.g. Microsoft, Google, Amazon, Atlassian, Goldman Sachs, high-growth startups)?\n"
                    "- What is your target placement or internship timeline (e.g. 2 months, 6 months, next placement season)?"
                )
            else:
                reply = (
                    "Could you specify the primary programming languages (e.g. C++, Python, Java) "
                    "and any frameworks or projects you've built so far?"
                )

        elif stage == "CAREER_AMBITIONS":
            session["current_stage"] = "INTERESTS_AND_PREFERENCES"
            companies_str = ", ".join(ext.get("target_companies", ["Tier-1 Tech"]))
            reply = (
                f"Target locked on **{ext['dream_role']}** (aiming for **{companies_str}**).\n\n"
                "To make sure your learning roadmap is engaging and sustainable:\n"
                "- Which technical areas do you genuinely enjoy working on (e.g., backend systems, web apps, algorithm optimization, distributed architecture)?\n"
                "- Are there any areas you strongly dislike or find draining?\n"
                "- How do you learn best: building hands-on projects, doing competitive coding, watching conceptual breakdowns, or reading documentation?"
            )

        elif stage == "INTERESTS_AND_PREFERENCES":
            session["current_stage"] = "PRACTICAL_CONSTRAINTS"
            reply = (
                "Understood. Balancing ambition with practical constraints is how seniors at NITK actually crack Tier-1 offers.\n\n"
                "Let's look at your weekly bandwidth:\n"
                "- Roughly how many hours per day can you commit on weekdays vs. weekends?\n"
                "- Do you have midterms, finals, or other major academic commitments coming up in the next 4–6 weeks?\n"
                "- Do you prefer free open-source resources (documentation, curated YouTube, LeetCode) or paid courses?"
            )

        elif stage == "PRACTICAL_CONSTRAINTS":
            session["current_stage"] = "COMPLETED"
            is_complete = True

            # Save full extracted data to DB
            StudentProfileDAO.update(
                user_id=student_id,
                college=ext["college"],
                department=ext["department"],
                current_year=ext["current_year"],
                current_semester=ext["current_semester"],
                cgpa=ext["cgpa"],
                dream_role=ext["dream_role"],
                target_companies=ext["target_companies"],
                interests=ext["interests"],
                dislikes=ext["dislikes"],
                constraints_json=ext["constraints_json"],
                weekly_hours=ext["weekly_hours"],
                onboarding_state="completed"
            )

            hours_total = sum(ext["weekly_hours"].values()) if isinstance(ext["weekly_hours"], dict) else 20.0
            reply = (
                f"🎉 **Onboarding Complete, {student_name}!**\n\n"
                f"I've built your structured profile based on our conversation:\n"
                f"- **Academic Standing**: {ext['college']} — {ext['department']} (Year {ext['current_year']}, Semester {ext['current_semester']})"
                + (f" | CGPA: {ext['cgpa']}\n" if ext['cgpa'] else "\n")
                + f"- **Target Career Role**: {ext['dream_role']} targeting {', '.join(ext['target_companies'][:3])}\n"
                + f"- **Identified Skills**: {', '.join(ext['skills']) if ext['skills'] else 'C++, OOP, DSA'}\n"
                + f"- **Weekly Commitment**: ~{hours_total:.1f} hours/week allocated across your schedule\n"
                + f"- **Status**: Saved to database & ready for roadmap generation.\n\n"
                "👉 **Next Step**: Click **'Generate Career Roadmap'** or say *'Generate my roadmap'* to synthesize your personalized, milestone-driven learning plan with prerequisite ordering and senior benchmarks!"
            )

        else: # Already completed
            reply = (
                f"Your profile is active, {student_name}! Your target is **{ext['dream_role']}**.\n"
                "You can generate or recalibrate your roadmap, inspect your skill workspace, submit project evidence, or ask me any strategic career question."
            )
            is_complete = True

        session["history"].append({"sender": "mentor", "text": reply})

        return {
            "reply": reply,
            "current_stage": session["current_stage"],
            "extracted_data": ext,
            "is_complete": is_complete
        }

    @classmethod
    def _extract_entities_from_text(cls, text, ext, stage="ACADEMIC"):
        """Pattern extraction heuristic updating profile dictionary."""
        text_lower = text.lower()

        # Dislikes / topics to avoid
        dislike_m = re.search(r"(?:dislike|hate|avoid|not interested in)\s+([^.,;]+)", text_lower)
        if dislike_m:
            disliked_item = dislike_m.group(1).strip()
            ext["dislikes"] = list(set(ext.get("dislikes", []) + [disliked_item.title()]))

        # College / University
        if "nitk" in text_lower or "surathkal" in text_lower:
            ext["college"] = "NIT Surathkal"
        elif "iit" in text_lower:
            m = re.search(r"\b(iit\s+[a-z]+)\b", text, re.I)
            if m: ext["college"] = m.group(1).upper()
        elif "iiit" in text_lower:
            m = re.search(r"\b(iiit\s+[a-z]+)\b", text, re.I)
            if m: ext["college"] = m.group(1).upper()

        # Department
        if "cse" in text_lower or "computer science" in text_lower:
            ext["department"] = "Computer Science and Engineering"
        elif "it" in text_lower or "information technology" in text_lower:
            ext["department"] = "Information Technology"
        elif "ece" in text_lower or "electronics" in text_lower:
            ext["department"] = "Electronics and Communication Engineering"
        elif "mechanical" in text_lower:
            ext["department"] = "Mechanical Engineering"

        # Year and Semester
        year_m = re.search(r"\b([1-4])(?:st|nd|rd|th)?\s*(?:year|yr)\b", text_lower)
        if year_m:
            yr = int(year_m.group(1))
            ext["current_year"] = yr
            ext["current_semester"] = yr * 2 - 1

        sem_m = re.search(r"\b(?:sem|semester)\s*([1-8])\b", text_lower)
        if sem_m:
            sem = int(sem_m.group(1))
            ext["current_semester"] = sem
            ext["current_year"] = (sem + 1) // 2

        # CGPA
        cgpa_m = re.search(r"\b(?:cgpa|gpa|pointer|pointer is)?\s*([6-9]\.[0-9]{1,2}|10(?:\.0)?)\b", text_lower)
        if cgpa_m:
            try:
                ext["cgpa"] = float(cgpa_m.group(1))
            except ValueError:
                pass

        # Target Role - update during career ambition stage or if explicitly declared
        is_role_stage = (stage in ["ACADEMIC", "CAREER_AMBITIONS"]) or bool(re.search(r"\b(role|dream|target|aiming for|aspire)\b", text_lower))
        if is_role_stage and not (dislike_m and any(w in dislike_m.group(1) for w in ["sde", "software", "backend", "frontend", "full stack", "ml", "data"])):
            if re.search(r"\b(sde(?:-[12])?|software\s+development\s+engineer|software\s+engineer)\b", text_lower):
                ext["dream_role"] = "SDE"
            elif re.search(r"\b(backend(?:\s+engineer|\s+dev)?)\b", text_lower):
                ext["dream_role"] = "Backend Engineer"
            elif re.search(r"\b(frontend|full\s*stack|fullstack)\b", text_lower):
                ext["dream_role"] = "Full-Stack Dev"
            elif re.search(r"\b(machine\s+learning|ml\s+engineer|ai\s+engineer|artificial\s+intelligence)\b", text_lower):
                ext["dream_role"] = "ML Engineer"
            elif re.search(r"\b(data\s+engineer|data\s+scientist|data\s+science)\b", text_lower):
                ext["dream_role"] = "Data Engineer"

        # Target Companies
        target_comps = []
        popular_companies = ["Microsoft", "Google", "Amazon", "Uber", "Oracle", "Goldman Sachs", "Atlassian", "Adobe", "Flipkart", "Wells Fargo", "DE Shaw"]
        for comp in popular_companies:
            if comp.lower() in text_lower:
                target_comps.append(comp)
        if target_comps:
            ext["target_companies"] = list(set(ext.get("target_companies", []) + target_comps))

        # Skills
        found_skills = set(ext.get("skills", []))
        for pattern, canonical_name in KNOWN_SKILLS.items():
            if match_skill_in_text(pattern, text_lower):
                found_skills.add(canonical_name)
        if found_skills:
            ext["skills"] = sorted(list(found_skills))

        # Weekly hours
        hours_m = re.search(r"(\d{1,2})\s*(?:hours|hrs|hr)\s*(?:a|per)?\s*(?:day|daily)", text_lower)
        if hours_m:
            daily = float(hours_m.group(1))
            ext["weekly_hours"] = {
                "Monday": daily, "Tuesday": daily, "Wednesday": daily,
                "Thursday": daily, "Friday": daily, "Saturday": daily * 1.5, "Sunday": daily * 1.5
            }
        else:
            weekly_m = re.search(r"(\d{1,2})\s*(?:hours|hrs)\s*(?:a|per)?\s*week", text_lower)
            if weekly_m:
                total_w = float(weekly_m.group(1))
                daily = round(total_w / 7.0, 1)
                ext["weekly_hours"] = {
                    "Monday": daily, "Tuesday": daily, "Wednesday": daily,
                    "Thursday": daily, "Friday": daily, "Saturday": daily, "Sunday": daily
                }

        # Constraints
        if "exam" in text_lower or "midterm" in text_lower or "finals" in text_lower:
            ext["constraints_json"]["exam_period"] = True
            ext["constraints_json"]["exam_note"] = "Upcoming examinations noted."

        # Learning Preferences
        if "project" in text_lower or "building" in text_lower:
            ext["interests"].append("Hands-on Projects")
        if "leetcode" in text_lower or "problem solving" in text_lower:
            ext["interests"].append("DSA Problem Solving")
        ext["interests"] = list(set(ext.get("interests", [])))
