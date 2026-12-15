import math
from typing import Dict, Any, List

class CareerIndexEngine:
    """
    Rukie's Fair Proof-of-Work Career Index Calculator.
    Enforces the rules:
    - No tests, verification through evidence.
    - Tiers: Self-Reported (weight: 0.3), Artifact-Verified (weight: 0.8), Network-Verified (weight: 1.0).
    - Composite Components:
        1. Proof of Work (40%)
        2. Skill Coverage (25%)
        3. Journey Completion (20%)
        4. Momentum / Consistency (15%)
    """

    VERIFICATION_WEIGHTS = {
        "self_reported": 0.30,
        "artifact_verified": 0.80,
        "network_verified": 1.00
    }

    @classmethod
    def calculate_index(cls, student_profile: Dict[str, Any]) -> Dict[str, Any]:
        # 1. Proof of Work Score (Max 400 pts)
        artifacts = student_profile.get("artifacts", [])
        pow_score = 0.0
        
        for art in artifacts:
            tier = art.get("verification_tier", "self_reported")
            multiplier = cls.VERIFICATION_WEIGHTS.get(tier, 0.3)
            art_type = art.get("type", "project")

            base_points = 50.0 # default project
            if art_type == "deployed_project":
                base_points = 90.0
            elif art_type == "hackathon_win":
                base_points = 120.0
            elif art_type == "internship_offer":
                base_points = 200.0
            elif art_type == "leetcode_milestone":
                # e.g., 200+ solved
                solved = art.get("solved_count", 50)
                base_points = min(150.0, solved * 0.4)

            pow_score += (base_points * multiplier)

        pow_final = min(400.0, pow_score)

        # 2. Skill Coverage Score (Max 250 pts)
        verified_skills = student_profile.get("verified_skills", [])
        required_skills = ["C++", "DSA", "OOP", "DBMS", "OS", "System Design", "Git", "Web Dev / REST APIs"]
        covered_count = sum(1 for s in required_skills if s.lower() in [vs.lower() for vs in verified_skills])
        skill_coverage_pct = round((covered_count / len(required_skills)) * 100, 1)
        skill_final = min(250.0, (covered_count / len(required_skills)) * 250.0)

        # 3. Journey Completion (Max 200 pts)
        completed_tasks = len(student_profile.get("completed_task_ids", []))
        total_tasks = max(1, student_profile.get("total_roadmap_tasks", 35))
        completion_ratio = min(1.0, completed_tasks / total_tasks)
        completion_final = completion_ratio * 200.0

        # 4. Momentum Score (Max 150 pts)
        weekly_active_days = min(7, student_profile.get("weekly_active_days", 4))
        streak_weeks = min(12, student_profile.get("active_weeks_streak", 3))
        momentum_final = min(150.0, (weekly_active_days / 7.0) * 80.0 + (streak_weeks / 12.0) * 70.0)

        total_career_index = round(pow_final + skill_final + completion_final + momentum_final)

        # Peer Context & Readiness Level
        if total_career_index >= 750:
            readiness_tier = "Tier-1 SDE Ready (Google / Microsoft Bar)"
            badge = "Master of Code & Systems"
        elif total_career_index >= 550:
            readiness_tier = "Placement Strong (Amazon / Oracle Bar)"
            badge = "Verified Builder"
        elif total_career_index >= 350:
            readiness_tier = "Internship Ready (Mid-Cycle Competitor)"
            badge = "Active Contributor"
        else:
            readiness_tier = "Foundation Building (Early Sprint)"
            badge = "Rising Challenger"

        return {
            "career_index_score": total_career_index,
            "max_score": 1000,
            "readiness_tier": readiness_tier,
            "badge": badge,
            "breakdown": {
                "proof_of_work": {
                    "score": round(pow_final, 1),
                    "max": 400,
                    "weight": "40%",
                    "detail": f"{len(artifacts)} verified artifacts linked"
                },
                "skill_coverage": {
                    "score": round(skill_final, 1),
                    "max": 250,
                    "weight": "25%",
                    "detail": f"{covered_count}/{len(required_skills)} core skills verified ({skill_coverage_pct}%)"
                },
                "journey_completion": {
                    "score": round(completion_final, 1),
                    "max": 200,
                    "weight": "20%",
                    "detail": f"{completed_tasks}/{total_tasks} roadmap checkpoints finished"
                },
                "momentum": {
                    "score": round(momentum_final, 1),
                    "max": 150,
                    "weight": "15%",
                    "detail": f"{weekly_active_days} active days this week, {streak_weeks} week streak"
                }
            }
        }

