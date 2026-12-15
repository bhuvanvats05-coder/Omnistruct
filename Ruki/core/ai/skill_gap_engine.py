import os
import json

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA_DIR = os.path.join(BASE_DIR, "data")

ROLE_REQUIREMENTS = {
    "SDE": {
        "title": "Software Development Engineer (SDE-1)",
        "core_skills": [
            {"id": "mod_1", "name": "C++ STL / Java Collections", "category": "DSA", "priority": "high", "hours": 20, "prereq": []},
            {"id": "mod_2", "name": "Linear Data Structures & Two Pointers", "category": "DSA", "priority": "high", "hours": 40, "prereq": ["mod_1"]},
            {"id": "mod_3", "name": "Trees & Binary Search Trees", "category": "DSA", "priority": "high", "hours": 60, "prereq": ["mod_2"]},
            {"id": "mod_4", "name": "Graph Algorithms & BFS/DFS", "category": "DSA", "priority": "high", "hours": 50, "prereq": ["mod_3"]},
            {"id": "mod_5", "name": "Dynamic Programming Patterns", "category": "DSA", "priority": "high", "hours": 60, "prereq": ["mod_2", "mod_3"]},
            {"id": "mod_6", "name": "Full-Stack Proof-of-Work Project", "category": "Dev", "priority": "medium", "hours": 30, "prereq": []},
            {"id": "mod_7", "name": "Operating Systems (OS)", "category": "Core CS", "priority": "high", "hours": 30, "prereq": []},
            {"id": "mod_8", "name": "DBMS & SQL", "category": "Core CS", "priority": "high", "hours": 30, "prereq": []},
            {"id": "mod_9", "name": "Low-Level Design (LLD)", "category": "System Design", "priority": "medium", "hours": 40, "prereq": ["mod_1"]},
            {"id": "mod_10", "name": "Company OA Sprints", "category": "Placement", "priority": "high", "hours": 30, "prereq": ["mod_4", "mod_5"]},
            {"id": "mod_11", "name": "Mock Interviews & Behavioral Prep", "category": "Placement", "priority": "high", "hours": 30, "prereq": ["mod_10"]}
        ],
        "expected_leetcode_by_sem": {
            1: 25, 2: 70, 3: 150, 4: 250, 5: 350, 6: 400, 7: 450, 8: 450
        }
    },
    "Backend Engineer": {
        "title": "Backend Systems Engineer",
        "core_skills": [
            {"id": "mod_1", "name": "C++ STL / Java Collections", "category": "DSA", "priority": "high", "hours": 20, "prereq": []},
            {"id": "mod_2", "name": "Linear Data Structures & Two Pointers", "category": "DSA", "priority": "high", "hours": 40, "prereq": ["mod_1"]},
            {"id": "mod_8", "name": "DBMS & SQL", "category": "Core CS", "priority": "critical", "hours": 40, "prereq": []},
            {"id": "mod_7", "name": "Operating Systems (OS)", "category": "Core CS", "priority": "high", "hours": 35, "prereq": []},
            {"id": "mod_6", "name": "Full-Stack Proof-of-Work Project", "category": "Dev", "priority": "high", "hours": 40, "prereq": ["mod_8"]},
            {"id": "mod_4", "name": "Graph Algorithms & BFS/DFS", "category": "DSA", "priority": "medium", "hours": 40, "prereq": ["mod_2"]},
            {"id": "mod_9", "name": "Low-Level Design (LLD)", "category": "System Design", "priority": "critical", "hours": 45, "prereq": ["mod_1"]},
            {"id": "mod_10", "name": "Company OA Sprints", "category": "Placement", "priority": "high", "hours": 30, "prereq": ["mod_2"]}
        ],
        "expected_leetcode_by_sem": {
            1: 20, 2: 60, 3: 120, 4: 200, 5: 300, 6: 350, 7: 380, 8: 380
        }
    },
    "Full-Stack Dev": {
        "title": "Full-Stack Web Engineer",
        "core_skills": [
            {"id": "mod_1", "name": "C++ STL / Java Collections", "category": "DSA", "priority": "medium", "hours": 20, "prereq": []},
            {"id": "mod_2", "name": "Linear Data Structures & Two Pointers", "category": "DSA", "priority": "high", "hours": 35, "prereq": ["mod_1"]},
            {"id": "mod_6", "name": "Full-Stack Proof-of-Work Project", "category": "Dev", "priority": "critical", "hours": 50, "prereq": []},
            {"id": "mod_8", "name": "DBMS & SQL", "category": "Core CS", "priority": "high", "hours": 30, "prereq": []},
            {"id": "mod_3", "name": "Trees & Binary Search Trees", "category": "DSA", "priority": "medium", "hours": 40, "prereq": ["mod_2"]},
            {"id": "mod_9", "name": "Low-Level Design (LLD)", "category": "System Design", "priority": "medium", "hours": 30, "prereq": ["mod_6"]},
            {"id": "mod_10", "name": "Company OA Sprints", "category": "Placement", "priority": "high", "hours": 25, "prereq": ["mod_2"]}
        ],
        "expected_leetcode_by_sem": {
            1: 15, 2: 50, 3: 100, 4: 180, 5: 250, 6: 300, 7: 320, 8: 320
        }
    }
}

class SkillGapEngine:
    """
    Evaluates student profile, declared & extracted competencies against
    target role requirements and real NITK senior placement benchmarks.
    """

    @classmethod
    def diagnose_gaps(cls, student_profile):
        role_key = cls._normalize_role(student_profile.get("dream_role", "SDE"))
        role_spec = ROLE_REQUIREMENTS.get(role_key, ROLE_REQUIREMENTS["SDE"])

        declared_skills = set()
        # Merge skills from profile fields
        for s in student_profile.get("verified_skills", []):
            declared_skills.add(s.lower())
        for s in student_profile.get("interests", []):
            if isinstance(s, str): declared_skills.add(s.lower())

        current_sem = student_profile.get("current_semester", 3)
        current_lc = student_profile.get("leetcode_solved", 0)
        expected_lc = role_spec["expected_leetcode_by_sem"].get(current_sem, 200)

        missing_critical = []
        needs_reinforcement = []
        mastered = []

        for req in role_spec["core_skills"]:
            is_present = cls._is_skill_present(req["name"], req["category"], declared_skills)
            if is_present:
                mastered.append({
                    "id": req["id"],
                    "name": req["name"],
                    "category": req["category"],
                    "status": "mastered",
                    "reason": "Declared competency in profile / verified evidence."
                })
            else:
                gap_item = {
                    "id": req["id"],
                    "name": req["name"],
                    "category": req["category"],
                    "priority": req["priority"],
                    "estimated_hours": req["hours"],
                    "prerequisites": req["prereq"],
                    "status": "missing_critical" if req["priority"] in ["high", "critical"] else "needs_reinforcement",
                    "reason": f"Required for {role_spec['title']} screening rounds."
                }
                if req["priority"] in ["high", "critical"]:
                    missing_critical.append(gap_item)
                else:
                    needs_reinforcement.append(gap_item)

        # Competitive coding delta
        lc_gap = max(0, expected_lc - current_lc)
        lc_assessment = {
            "current_solved": current_lc,
            "benchmark_for_sem": expected_lc,
            "gap_count": lc_gap,
            "standing": "On Track" if lc_gap <= 20 else "Behind Senior Benchmark"
        }

        # Project readiness
        projects_count = student_profile.get("projects_count", 0)
        if "artifacts" in student_profile and isinstance(student_profile["artifacts"], list):
            projects_count = max(projects_count, len([a for a in student_profile["artifacts"] if a.get("type") == "deployed_project"]))

        project_assessment = {
            "current_projects": projects_count,
            "required_projects": 2,
            "gap": max(0, 2 - projects_count),
            "recommendation": "Build and deploy 1 end-to-end fullstack project with live URL and architecture diagram." if projects_count < 2 else "Project portfolio meets standard."
        }

        return {
            "target_role": role_spec["title"],
            "current_semester": current_sem,
            "missing_critical": missing_critical,
            "needs_reinforcement": needs_reinforcement,
            "mastered": mastered,
            "leetcode_assessment": lc_assessment,
            "project_assessment": project_assessment,
            "total_pending_skills": len(missing_critical) + len(needs_reinforcement)
        }

    @staticmethod
    def _normalize_role(role_name):
        r = role_name.lower()
        if "backend" in r: return "Backend Engineer"
        if "full" in r or "stack" in r or "frontend" in r: return "Full-Stack Dev"
        return "SDE"

    @staticmethod
    def _is_skill_present(req_name, category, declared_skills):
        req_lower = req_name.lower()
        for d in declared_skills:
            # Direct exact or substring match
            if d == req_lower or (len(d) > 3 and d in req_lower):
                return True
            # Specific domain matching
            if "c++" in req_lower and ("c++" in d or "stl" in d):
                return True
            if "linear" in req_lower and any(w in d for w in ["linear", "array", "linked list", "stack", "queue"]):
                return True
            if "tree" in req_lower and any(w in d for w in ["tree", "bst", "binary search tree"]):
                return True
            if "graph" in req_lower and any(w in d for w in ["graph", "bfs", "dfs", "dijkstra"]):
                return True
            if "dynamic" in req_lower and any(w in d for w in ["dynamic programming", " dp", "dp "]):
                return True
            if ("dbms" in req_lower or "sql" in req_lower) and any(w in d for w in ["sql", "dbms", "database", "postgres", "mysql"]):
                return True
            if "operating" in req_lower and any(w in d for w in ["operating system", " os", "linux"]):
                return True
            if "low-level" in req_lower and any(w in d for w in ["low-level design", "lld", "design pattern", "solid"]):
                return True
            if "full-stack" in req_lower and any(w in d for w in ["full stack", "fullstack", "react", "node", "django", "express"]):
                return True
        return False
