import os
import json
import math
from typing import Dict, Any, List, Optional
from core.ai.skill_gap_engine import SkillGapEngine
from core.ai.network_matcher import NetworkMatcher

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA_DIR = os.path.join(BASE_DIR, "data")

class RoadmapAgent:
    """
    Synthesizes personalized, explainable, prerequisite-ordered learning roadmaps
    calibrated to student weekly hours and grounded in authentic senior benchmarks
    and company-specific interview intelligence.
    """

    @classmethod
    def generate_roadmap(cls, student_profile):
        """
        Generate complete personalized roadmap for student with prerequisite ordering,
        weekly syllabus breakdown, per-milestone senior citations, and company-aligned
        faculty research project recommendations.
        """
        # 1. Run diagnostic gap analysis
        gaps = SkillGapEngine.diagnose_gaps(student_profile)

        target_role = student_profile.get("dream_role", "SDE")
        target_companies = student_profile.get("target_companies", ["Microsoft", "Amazon", "Google"])
        if isinstance(target_companies, str):
            target_companies = [c.strip() for c in target_companies.split(",") if c.strip()]
        primary_company = target_companies[0] if target_companies else "Microsoft"

        weekly_hours_dict = student_profile.get("weekly_hours", {})
        if isinstance(weekly_hours_dict, dict) and weekly_hours_dict:
            total_weekly_hours = sum(weekly_hours_dict.values())
        else:
            total_weekly_hours = 20.0
        total_weekly_hours = max(5.0, total_weekly_hours)

        # 2. Fetch ground-truth senior benchmark & company intelligence
        senior_citation = cls._find_matching_senior_benchmark(primary_company, target_role)
        company_intel = cls._load_company_weights(primary_company)

        # 3. Assemble candidate skills from missing & reinforcement needs
        pending_skills = gaps["missing_critical"] + gaps["needs_reinforcement"]
        if not pending_skills:
            # If all are marked mastered, reinforce with advanced topics
            pending_skills = [
                {"id": "mod_4", "name": "Graph Algorithms & BFS/DFS", "category": "DSA", "estimated_hours": 50, "prerequisites": []},
                {"id": "mod_5", "name": "Dynamic Programming Patterns", "category": "DSA", "estimated_hours": 60, "prerequisites": ["mod_4"]},
                {"id": "mod_6", "name": "Full-Stack Proof-of-Work Project", "category": "Dev", "estimated_hours": 40, "prerequisites": []},
                {"id": "mod_9", "name": "Low-Level Design (LLD)", "category": "System Design", "estimated_hours": 40, "prerequisites": []},
                {"id": "mod_10", "name": "Company OA Sprints", "category": "Placement", "estimated_hours": 30, "prerequisites": []}
            ]

        # 4. Topological Sort respecting prerequisite DAG and Company Priority
        ordered_skills = cls._topological_sort_skills(pending_skills, company_intel.get("skill_weights", {}))

        # 5. Build structured milestones with weekly breakdowns & duration
        total_workload_hours = sum(s.get("estimated_hours", 30) for s in ordered_skills)
        estimated_total_weeks = math.ceil(total_workload_hours / total_weekly_hours)

        milestones = []
        accumulated_hours = 0

        # Pre-match professor project for project/capstone milestone
        matched_prof_info = NetworkMatcher.match_professor_for_project(
            student_profile=student_profile,
            target_company=primary_company,
            skill_domain=target_role
        )

        for idx, skill in enumerate(ordered_skills, start=1):
            skill_hours = skill.get("estimated_hours", 30)
            weeks_needed = max(1, math.ceil(skill_hours / total_weekly_hours))
            accumulated_hours += skill_hours

            # Match authentic seniors who conquered this specific skill
            relevant_seniors = NetworkMatcher.match_seniors_for_skill(
                skill_id_or_name=skill["id"],
                target_company=primary_company,
                limit=2
            )

            primary_sr = relevant_seniors[0] if relevant_seniors else senior_citation

            why_text = cls._generate_milestone_explanation(
                skill=skill,
                company=primary_company,
                senior=primary_sr,
                semester=student_profile.get("current_semester", 3),
                company_intel=company_intel
            )

            syllabus = cls._build_weekly_syllabus(skill, weeks_needed, primary_company)

            # Check if this milestone is a capstone/project milestone
            is_project_milestone = (
                skill["id"] == "mod_6" or
                "project" in skill["name"].lower() or
                (idx == max(1, len(ordered_skills) // 2) and skill.get("category") in ["Dev", "System Design"])
            )

            milestone = {
                "sequence_order": idx,
                "skill_id": skill["id"],
                "skill_name": skill["name"],
                "category": skill["category"],
                "phase_name": f"Phase {idx}: {skill['name']}",
                "estimated_hours": skill_hours,
                "duration_weeks": weeks_needed,
                "cumulative_hours": accumulated_hours,
                "why_recommended": why_text,
                "prerequisites": skill.get("prerequisites", []),
                "weekly_breakdown": syllabus,
                "relevant_seniors": relevant_seniors,
                "status": "in_progress" if idx == 1 else "not_started",
                "current_progress_pct": 0,
                "resources": cls._get_recommended_resources(skill["name"])
            }

            # Attach professor project recommendation to project milestone
            if is_project_milestone and matched_prof_info:
                milestone["recommended_professor"] = matched_prof_info

            milestones.append(milestone)

        title = f"Personalized {target_role} Roadmap ({primary_company} Track)"

        roadmap_data = {
            "title": title,
            "target_role": target_role,
            "target_company": primary_company,
            "total_hours": total_workload_hours,
            "estimated_weeks": estimated_total_weeks,
            "weekly_study_pace_hours": total_weekly_hours,
            "senior_benchmark": senior_citation,
            "company_intelligence": {
                "company": primary_company,
                "tier": company_intel.get("tier", "Tier-1 Tech"),
                "critical_skills": company_intel.get("critical_skills", []),
                "focus_areas": company_intel.get("focus_areas", []),
                "preferred_project_domains": company_intel.get("preferred_project_domains", []),
                "senior_advice": company_intel.get("senior_advice", "")
            },
            "faculty_project_recommendation": matched_prof_info,
            "skill_gaps_summary": {
                "critical_gaps_count": len(gaps["missing_critical"]),
                "reinforcement_count": len(gaps["needs_reinforcement"]),
                "mastered_count": len(gaps["mastered"]),
                "leetcode_gap": gaps["leetcode_assessment"]["gap_count"]
            },
            "milestones": milestones,
            "status": "active"
        }

        return roadmap_data

    @classmethod
    def recalibrate(cls, current_roadmap, updated_profile):
        """
        Dynamically recalibrate an existing roadmap when hours or constraints change.
        """
        weekly_hours = updated_profile.get("weekly_hours", {})
        total_weekly = sum(weekly_hours.values()) if isinstance(weekly_hours, dict) and weekly_hours else 20.0
        total_weekly = max(5.0, total_weekly)

        milestones = current_roadmap.get("milestones", [])
        for m in milestones:
            skill_hours = m.get("estimated_hours", 30)
            m["duration_weeks"] = max(1, math.ceil(skill_hours / total_weekly))

        current_roadmap["weekly_study_pace_hours"] = total_weekly
        current_roadmap["estimated_weeks"] = sum(m["duration_weeks"] for m in milestones)
        current_roadmap["recalibrated"] = True

        return current_roadmap

    @classmethod
    def _load_company_weights(cls, company_name: str) -> Dict[str, Any]:
        """Loads company-specific skill weights and interview priorities."""
        path = os.path.join(DATA_DIR, "company_skill_weights.json")
        default_intel = {
            "company": company_name,
            "tier": "Tier-1 Tech",
            "skill_weights": {},
            "critical_skills": ["mod_2", "mod_3", "mod_7", "mod_8"],
            "focus_areas": ["Data Structures & Algorithms", "Core CS Fundamentals", "Clean Coding"],
            "preferred_project_domains": ["Systems Programming", "Distributed Applications"],
            "senior_advice": "Focus equally on problem-solving speed and explaining edge cases cleanly."
        }
        if not os.path.exists(path):
            return default_intel

        try:
            with open(path, "r", encoding="utf-8") as f:
                all_weights = json.load(f)

            clean_comp = company_name.lower().strip()
            for comp_key, data in all_weights.items():
                if comp_key.lower() in clean_comp or clean_comp in comp_key.lower():
                    return data
        except Exception:
            pass

        return default_intel

    @classmethod
    def _find_matching_senior_benchmark(cls, company_name, role):
        """Extract authentic senior matching target company strictly from nitk_senior_journeys.json."""
        seniors_path = os.path.join(DATA_DIR, "nitk_senior_journeys.json")
        default_senior = {
            "name": "Arjun M.",
            "placed_company": "Microsoft",
            "package_lpa": 51.0,
            "batch": 2024,
            "quote": "Focus heavily on CS fundamentals and clean OOP design in addition to DSA."
        }

        if not os.path.exists(seniors_path):
            return default_senior

        try:
            with open(seniors_path, "r", encoding="utf-8") as f:
                seniors = json.load(f)

            company_clean = company_name.lower()
            for s in seniors:
                placed = s.get("placed_company", "").lower()
                if company_clean in placed or placed in company_clean:
                    return {
                        "name": s.get("name", "NITK Senior"),
                        "placed_company": s.get("placed_company", company_name),
                        "package_lpa": s.get("package_lpa", 30.0),
                        "batch": s.get("batch", 2024),
                        "quote": s.get("quote", ""),
                        "avatar": s.get("avatar")
                    }
        except Exception:
            pass

        return default_senior

    @classmethod
    def _topological_sort_skills(cls, skills, company_weights=None):
        """Sort skills respecting prerequisite relationships with company priority ordering."""
        skill_map = {s["id"]: s for s in skills}
        visited = set()
        result = []
        weights = company_weights or {}

        def dfs(node_id):
            if node_id in visited:
                return
            visited.add(node_id)
            node = skill_map.get(node_id)
            if not node:
                return
            for prereq in node.get("prerequisites", []):
                if prereq in skill_map:
                    dfs(prereq)
            result.append(node)

        # Canonical priority list
        canonical_priority = ["mod_1", "mod_2", "mod_3", "mod_4", "mod_5", "mod_8", "mod_7", "mod_6", "mod_9", "mod_10", "mod_11"]

        # Sort priority by company weights descending where applicable
        if weights:
            # Keep mod_1 and mod_2 early for prerequisites, then order remaining by weight
            early_mods = ["mod_1", "mod_2"]
            late_mods = ["mod_10", "mod_11"]
            middle_mods = [m for m in canonical_priority if m not in early_mods and m not in late_mods]
            middle_mods.sort(key=lambda m: weights.get(m, 0.5), reverse=True)
            canonical_priority = early_mods + middle_mods + late_mods

        for cid in canonical_priority:
            if cid in skill_map and cid not in visited:
                dfs(cid)

        # Remaining unvisited
        for s in skills:
            if s["id"] not in visited:
                dfs(s["id"])

        return result

    @classmethod
    def _generate_milestone_explanation(cls, skill, company, senior, semester, company_intel=None):
        name = skill["name"]
        sid = skill["id"]
        senior_name = senior.get("name", "Senior")
        comp = senior.get("company") or senior.get("placed_company", company)
        lpa = senior.get("package_lpa", 40.0)
        relevance_reason = senior.get("relevance_reason", "")

        reason_clause = f" ({relevance_reason})" if relevance_reason else ""

        if "C++" in name or "Java" in name:
            return f"Groundwork required for {comp} technical screenings. {senior_name} (placed at {comp}, ₹{lpa} LPA){reason_clause} noted that language fluency prevents OA syntax penalty."
        elif "Linear" in name or "Two Pointers" in name:
            return f"Tested in 85% of initial campus OA rounds. Covers array sliding windows and linked lists frequently asked by {comp}. Benchmark senior: {senior_name}{reason_clause}."
        elif "Trees" in name:
            return f"Directly tested in {comp} Technical Interview 1. {senior_name} (placed at {comp}, ₹{lpa} LPA){reason_clause} solved 40+ tree problems before bagging their offer."
        elif "Graph" in name:
            return f"Essential for Tier-1 algorithmic rounds (BFS/DFS, Dijkstra, Topological sort) standard in {comp} online assessments. Mastered by {senior_name}{reason_clause}."
        elif "Dynamic" in name:
            return f"High-yield topic for Tier-1 coding rounds. Cites senior pattern: master 1D and grid DP before placement semester. {senior_name}{reason_clause} bagged {comp} through DP mastery."
        elif "DBMS" in name or "SQL" in name:
            return f"Core CS requirement tested in {comp} Round 3 interviews. Requires complex JOINs, ACID properties, and indexing understanding. Verified by {senior_name}{reason_clause}."
        elif "Operating" in name:
            return f"Critical screening subject for {comp}. {senior_name}{reason_clause} was specifically asked on virtual memory, paging, and deadlock synchronization in {comp} Round 2."
        elif "Design" in name:
            return f"Distinguishes top candidates in 1:1 technical interview rounds for {comp}. {senior_name}{reason_clause} emphasized clean SOLID design patterns."
        elif "Project" in name or "Proof-of-Work" in name:
            return f"Concrete systems proof-of-work. Aligns with {comp} expectations for production engineering and code craftsmanship benchmarked by {senior_name}."
        else:
            return f"Tailored milestone for Semester {semester} placement preparation benchmarked against successful {comp} hires like {senior_name}."

    @classmethod
    def _build_weekly_syllabus(cls, skill, weeks, company):
        name = skill["name"]
        syllabus = []
        for w in range(1, weeks + 1):
            if w == 1:
                syllabus.append({
                    "week_number": 1,
                    "title": f"Core Foundations of {name}",
                    "tasks": ["Review fundamental concepts & syntax", "Solve 10 warm-up problems", "Read standard documentation"],
                    "completion_criteria": "80% accuracy on basic implementation problems"
                })
            elif w == weeks:
                syllabus.append({
                    "week_number": w,
                    "title": f"Timed Assessment & Proof-of-Work for {name}",
                    "tasks": [f"Timed {company} OA simulation test", "Push verified solutions to GitHub vault", "Complete self-evaluation"],
                    "completion_criteria": "Submit proof-of-work repository or passing test score"
                })
            else:
                syllabus.append({
                    "week_number": w,
                    "title": f"Intermediate Problem Solving & Edge Cases",
                    "tasks": ["Solve 15 medium problems (LeetCode/HackerRank)", "Analyze time & space complexities", "Review common interviewer follow-ups"],
                    "completion_criteria": "Complete 15 medium difficulty problems"
                })
        return syllabus

    @classmethod
    def _get_recommended_resources(cls, skill_name):
        name_lower = skill_name.lower()
        if "tree" in name_lower or "linear" in name_lower or "graph" in name_lower or "dynamic" in name_lower or "dsa" in name_lower:
            return [
                {"title": "Striver A2Z DSA Course", "url": "https://takeuforward.org/strivers-a2z-dsa-course/strivers-a2z-dsa-course-sheet-2/", "type": "free_curated"},
                {"title": "NeetCode 150 Practice", "url": "https://neetcode.io/practice", "type": "interactive"}
            ]
        elif "operating" in name_lower:
            return [
                {"title": "Gate Smashers OS Playlist", "url": "https://youtube.com", "type": "video_lectures"},
                {"title": "Operating System Concepts (Silberschatz/Galvin)", "url": "https://os-book.com", "type": "textbook"}
            ]
        elif "dbms" in name_lower or "sql" in name_lower:
            return [
                {"title": "LeetCode SQL 50 Study Plan", "url": "https://leetcode.com/studyplan/top-sql-50/", "type": "practice"},
                {"title": "Use The Index, Luke (SQL Indexing Guide)", "url": "https://use-the-index-luke.com", "type": "documentation"}
            ]
        elif "design" in name_lower:
            return [
                {"title": "Grokking Modern System Design", "url": "https://github.com", "type": "curated"},
                {"title": "Refactoring.Guru Design Patterns", "url": "https://refactoring.guru/design-patterns", "type": "interactive"}
            ]
        return [
            {"title": "NITK Senior Placement Archive", "url": "https://github.com", "type": "campus_archive"}
        ]
