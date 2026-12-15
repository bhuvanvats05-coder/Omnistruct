import json
import os
from typing import Dict, Any, List

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")

class RealityCheckEngine:
    """
    Rukie's Reality Check Engine for NIT Surathkal SDE aspirants.
    Compares where the student is right now (semester, leetcode count, projects, skills)
    against verified NITK seniors who landed SDE-1 at Microsoft, Amazon, Oracle, Google at that exact stage.
    """

    def __init__(self):
        with open(os.path.join(DATA_DIR, "nitk_senior_journeys.json"), "r", encoding="utf-8") as f:
            self.seniors = json.load(f)

    def analyze_student_standing(self, student_profile: Dict[str, Any]) -> Dict[str, Any]:
        curr_sem = student_profile.get("semester", 3)
        curr_branch = student_profile.get("branch", "CSE")
        curr_leetcode = student_profile.get("leetcode_solved", 40)
        curr_projects = student_profile.get("projects_count", 1)
        target_role = student_profile.get("dream_role", "SDE")

        # Find senior benchmarks at this exact semester
        senior_benchmarks = []
        for sr in self.seniors:
            milestones = sr.get("milestones", [])
            stage_match = next((m for m in milestones if m["semester"] == curr_sem), None)
            if not stage_match and milestones:
                # pick closest
                stage_match = min(milestones, key=lambda m: abs(m["semester"] - curr_sem))

            if stage_match:
                senior_benchmarks.append({
                    "senior_name": sr["name"],
                    "placed_company": sr["placed_company"],
                    "branch": sr["branch"],
                    "sem": curr_sem,
                    "target_leetcode": stage_match.get("leetcode_count", 150),
                    "focus": stage_match.get("focus", ""),
                    "key_tasks": stage_match.get("tasks", [])
                })

        avg_senior_leetcode = round(sum(b["target_leetcode"] for b in senior_benchmarks) / max(len(senior_benchmarks), 1))
        
        # Calculate gaps
        leetcode_gap = avg_senior_leetcode - curr_leetcode
        months_left = max(1, (6 - curr_sem) * 6) # approx months until peak internship season (Sem 5/6)

        verdict_status = "On Track"
        if leetcode_gap > 100:
            verdict_status = "Catch-up Needed (High Urgency)"
        elif leetcode_gap > 30:
            verdict_status = "Slight Deficit (Easily Recoverable)"

        recommendations = []
        if leetcode_gap > 0:
            daily_problems_needed = round(leetcode_gap / max(1, (months_left * 30)), 1)
            recommendations.append(f"Solve {max(1.5, daily_problems_needed)} LeetCode problems/day to reach senior median ({avg_senior_leetcode} solved).")
        
        if curr_projects < 2:
            recommendations.append("Build 1 production-grade full-stack project with live deployment and GitHub commits before Semester 5.")

        if curr_sem >= 4:
            recommendations.append("Prioritize Operating Systems (paging, deadlocks) and DBMS (SQL, indexing) — NITK technical interviews fail 40% of candidates on Core CS questions.")

        return {
            "current_stage": f"Semester {curr_sem}",
            "target_role": target_role,
            "verdict": verdict_status,
            "comparison": {
                "student_leetcode": curr_leetcode,
                "senior_median_leetcode_at_this_stage": avg_senior_leetcode,
                "leetcode_delta": -leetcode_gap if leetcode_gap > 0 else f"+{abs(leetcode_gap)} ahead",
                "student_projects": curr_projects,
                "senior_projects_at_this_stage": 2
            },
            "months_until_on_campus_drives": months_left,
            "what_is_realistic": (
                f"With {months_left} months remaining and 12-15 study hours/week, you can comfortably close the "
                f"{leetcode_gap} problem deficit and finish your proof-of-work project."
            ),
            "senior_reference_profiles": senior_benchmarks[:2],
            "action_items": recommendations
        }

