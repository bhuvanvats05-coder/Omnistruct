from typing import Dict, Any, List
from core.db.models import SkillDAO, RoadmapDAO, RoadmapMilestoneDAO

class SkillCardGenerator:
    """
    Generates rich, interactive in-chat skill recommendation cards
    directly inside mentor conversation, eliminating navigation friction.
    """

    @classmethod
    def get_next_skill_card(cls, student_id: int, student_profile: Dict[str, Any]) -> Dict[str, Any]:
        """
        Determines the student's next pending skill from active roadmap or diagnostic
        and generates a complete interactive skill card with actionable parameters.
        """
        # 1. Fetch active roadmap and next incomplete milestone
        active_rm = RoadmapDAO.get_active_by_student_id(student_id)
        target_milestone = None

        if active_rm:
            milestones = RoadmapMilestoneDAO.get_by_roadmap_id(active_rm["id"])
            for m in milestones:
                if m.get("status") != "completed":
                    target_milestone = m
                    break
            if not target_milestone and milestones:
                target_milestone = milestones[-1]

        # 2. Skill details lookup
        skill_id = target_milestone.get("skill_id", "mod_2") if target_milestone else "mod_2"
        skill_record = SkillDAO.get_by_id(skill_id)

        skill_name = skill_record["name"] if skill_record else (target_milestone.get("skill_name") if target_milestone else "Linear Data Structures & Two Pointers")
        category = skill_record["category"] if skill_record else "DSA"
        description = skill_record.get("description", f"Mastery of {skill_name}") if skill_record else f"Core problem-solving foundation in {skill_name}"
        why_matters = skill_record.get("why_it_matters", "Tested in Tier-1 technical screenings.") if skill_record else "Tested in 85% of initial campus technical OAs."
        hours = skill_record.get("estimated_hours", 35) if skill_record else 35

        weekly_hours = student_profile.get("weekly_hours", {})
        total_weekly = sum(weekly_hours.values()) if isinstance(weekly_hours, dict) and weekly_hours else 20.0
        duration_weeks = max(1, round(hours / max(5.0, total_weekly)))

        # Weekly syllabus
        weekly_breakdown = target_milestone.get("weekly_breakdown", []) if target_milestone else []
        if not weekly_breakdown and skill_record and "standard_syllabus" in skill_record:
            weekly_breakdown = skill_record["standard_syllabus"]
        if not weekly_breakdown:
            weekly_breakdown = [
                {"week": 1, "topic": f"Foundations & Basic Implementation in {skill_name}"},
                {"week": 2, "topic": "Standard Patterns & Medium Problems"},
                {"week": 3, "topic": "Timed OA Simulation & Edge Cases"},
                {"week": 4, "topic": "Proof-of-Work Project / Submission"}
            ]

        # Recommended resources
        resources = cls._get_curated_resources(skill_name)

        card = {
            "type": "interactive_skill_card",
            "skill_id": skill_id,
            "milestone_id": target_milestone["id"] if target_milestone else None,
            "skill_name": skill_name,
            "category": category,
            "current_proficiency": "Declared / Foundation",
            "target_proficiency": "Tier-1 Interview Ready",
            "why_this_skill_matters": why_matters,
            "prerequisites": skill_record.get("prerequisites", []) if skill_record else ["C++ / Python Basics"],
            "estimated_hours": hours,
            "duration_weeks": duration_weeks,
            "weekly_study_schedule": weekly_breakdown,
            "recommended_resources": resources,
            "expected_learning_outcomes": [
                f"Solve standard {skill_name} medium problems under 30 minutes",
                "Explain optimal time & space complexity to interviewers",
                "Produce verifiable GitHub solutions repository"
            ],
            "assessment_requirements": "80% pass score on 5 mock OA questions + public GitHub proof",
            "related_projects": [f"{skill_name} Visualizer or Real-World Engine"],
            "career_relevance": f"Primary technical filter for {student_profile.get('dream_role', 'SDE')} roles",
            "current_progress": target_milestone.get("current_progress_pct", 0) if target_milestone else 0,
            "career_index_contribution": "+40 to +60 pts to Proof of Work upon verified submission",
            "action": {
                "label": "Start Learning",
                "endpoint": f"/api/skills/{skill_id}/workspace",
                "opens_workspace": True
            }
        }

        mentor_intro = (
            f"Based on your current profile and target of **{student_profile.get('dream_role', 'SDE')}**, "
            f"your next critical milestone is **{skill_name}**."
        )

        return {
            "mentor_intro": mentor_intro,
            "skill_card": card
        }

    @staticmethod
    def _get_curated_resources(skill_name: str) -> List[Dict[str, str]]:
        name_lower = skill_name.lower()
        if any(w in name_lower for w in ["linear", "tree", "graph", "dynamic", "dsa"]):
            return [
                {"name": "Striver's A2Z DSA Sheet", "url": "https://takeuforward.org/strivers-a2z-dsa-course/strivers-a2z-dsa-course-sheet-2/", "type": "Curated Sheet"},
                {"name": "NeetCode 150 Practice", "url": "https://neetcode.io/practice", "type": "Interactive Problems"}
            ]
        elif "os" in name_lower or "operating" in name_lower:
            return [
                {"name": "Gate Smashers OS Lecture Series", "url": "https://youtube.com", "type": "Video Series"},
                {"name": "Galvin Operating Systems Review", "url": "https://os-book.com", "type": "Textbook Guide"}
            ]
        elif "dbms" in name_lower or "sql" in name_lower:
            return [
                {"name": "LeetCode Top 50 SQL Study Plan", "url": "https://leetcode.com/studyplan/top-sql-50/", "type": "Practice Track"},
                {"name": "Use The Index, Luke (Indexing Deep Dive)", "url": "https://use-the-index-luke.com", "type": "Reference"}
            ]
        elif "design" in name_lower or "lld" in name_lower:
            return [
                {"name": "Refactoring.Guru Design Patterns", "url": "https://refactoring.guru/design-patterns", "type": "Interactive Visual Guide"},
                {"name": "Grokking Low Level Design", "url": "https://github.com", "type": "Case Studies"}
            ]
        return [
            {"name": "NITK Senior Placement Archive", "url": "https://github.com", "type": "Campus Notes"}
        ]

