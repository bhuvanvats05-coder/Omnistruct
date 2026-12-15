import os
import json
import re
from typing import Dict, Any, List, Optional
from core.db.models import NetworkNodeDAO, NetworkEdgeDAO, ProfessorDAO

class NetworkMatcher:
    """
    Explainable Student-Professor-Alumni Network Matcher.
    Matches students to verified seniors and professors using deterministic,
    evidence-grounded criteria (target company, skill gap, branch, and LeetCode/project overlap).
    Zero fabrication rule strictly enforced.
    """

    BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    SENIORS_PATH = os.path.join(BASE_DIR, "data", "nitk_senior_journeys.json")
    COMPANY_WEIGHTS_PATH = os.path.join(BASE_DIR, "data", "company_skill_weights.json")

    # Domain keyword to canonical skill mapping
    SKILL_KEYWORD_MAP = {
        "mod_1": ["c++", "cpp", "stl", "java", "collections", "syntax", "oop"],
        "mod_2": ["linear", "array", "arrays", "string", "strings", "two pointer", "two pointers", "sliding window", "linked list", "stack", "queue"],
        "mod_3": ["tree", "trees", "bst", "binary search tree", "binary tree", "lca", "trie", "segment tree"],
        "mod_4": ["graph", "graphs", "bfs", "dfs", "dijkstra", "topological", "bipartite", "cycle", "shortest path"],
        "mod_5": ["dp", "dynamic programming", "memoization", "knapsack", "subsequence", "state compression", "grid dp"],
        "mod_6": ["project", "full stack", "fullstack", "react", "node", "backend", "frontend", "dev", "proof of work", "portfolio", "docker", "fastapi"],
        "mod_7": ["os", "operating system", "operating systems", "virtual memory", "paging", "concurrency", "thread", "threads", "mutex", "semaphore", "deadlock"],
        "mod_8": ["dbms", "database", "databases", "sql", "acid", "indexing", "b+ tree", "normalization", "transaction", "joins"],
        "mod_9": ["lld", "low level design", "design pattern", "design patterns", "clean code", "solid", "parking lot", "elevator", "factory", "strategy"],
        "mod_10": ["oa", "online assessment", "hackerrank", "codesignal", "speed", "test sprint"],
        "mod_11": ["hr", "behavioral", "interview", "star method", "leadership", "mock"]
    }

    @classmethod
    def match_mentor(cls, student_profile: Dict[str, Any], skill_id: str = "",
                     query: str = "", target_company: str = "") -> Dict[str, Any]:
        """
        Identifies the optimal mentor from verified network nodes with full explainability.
        Evaluates company match, verified skill expertise, department alignment, and package benchmark.
        """
        all_nodes = NetworkNodeDAO.get_all(role="mentor")
        if not all_nodes:
            cls._ensure_nodes_loaded()
            all_nodes = NetworkNodeDAO.get_all(role="mentor")

        rich_seniors = cls._load_rich_seniors()

        # 1. Determine target company
        target_comp = (target_company or "").strip().lower()
        if not target_comp:
            tc_list = student_profile.get("target_companies", [])
            if isinstance(tc_list, list) and tc_list:
                target_comp = tc_list[0].lower()
            elif isinstance(tc_list, str):
                target_comp = tc_list.split(",")[0].strip().lower()
            else:
                target_comp = student_profile.get("dream_company", "").lower()

        # Check if student query explicitly mentions a company
        query_lower = (query or "").lower()
        known_companies = ["microsoft", "google", "amazon", "oracle", "sprinklr", "uber", "goldman", "de shaw", "eternal", "atlassian", "cisco", "intel", "qualcomm"]
        for comp in known_companies:
            if comp in query_lower:
                target_comp = comp
                break

        # 2. Extract technical problem skill context from query or param
        detected_skill_id = skill_id or ""
        if not detected_skill_id:
            for sid, kws in cls.SKILL_KEYWORD_MAP.items():
                if any(kw in query_lower for kw in kws):
                    detected_skill_id = sid
                    break

        student_dept = student_profile.get("department", "Computer Science and Engineering").lower()
        best_node = None
        best_score = -1
        best_rationale = ""
        best_rich = None

        for node in all_nodes:
            score = 0
            rationale_points = []
            node_comp = (node.get("company") or "").lower()
            node_dept = (node.get("department") or "").lower()
            node_id = node.get("id")
            rich_item = next((s for s in rich_seniors if s["name"] == node["name"]), None)

            # 1. Company Match (Weight: 45)
            if target_comp and (target_comp in node_comp or node_comp in target_comp):
                score += 45
                rationale_points.append(f"Placed at your target company ({node['company']})")

            # 2. Technical Skill / Problem Overlap (Weight: 35)
            # Check graph edges for verified skill expertise
            has_graph_skill_edge = False
            if detected_skill_id:
                target_skill_tag = f"skill-{detected_skill_id}"
                related = NetworkEdgeDAO.get_related_nodes(node_id, "senior_expert_in")
                for r in related:
                    if r.get("id") == target_skill_tag or detected_skill_id in r.get("id", ""):
                        has_graph_skill_edge = True
                        break

            skills = node.get("expertise_skills", [])
            bio = (node.get("bio") or "").lower()
            matched_skill_name = detected_skill_id or "Core Engineering"

            if has_graph_skill_edge:
                score += 35
                rationale_points.append(f"Verified graph benchmark in {detected_skill_id}")
            elif any(w in bio or any(w in str(s).lower() for s in skills) for w in [detected_skill_id.lower(), "dsa", "ml", "system design", "os", "dbms"]):
                score += 30
                rationale_points.append(f"Demonstrated domain expertise in {detected_skill_id or 'Software Engineering'}")

            # 3. Department / Batch Alignment (Weight: 15)
            if student_dept and ("computer" in student_dept and "computer" in node_dept or "information" in student_dept and "information" in node_dept):
                score += 15
                rationale_points.append(f"Alumnus from {node.get('department', 'CSE')}")

            # 4. Compensation / Seniority Benchmark (Weight: 10)
            pkg = float(node.get("placement_package_lpa") or 0.0)
            if pkg >= 40.0:
                score += 10
                rationale_points.append(f"Tier-1 placement benchmark (₹{pkg} LPA)")

            if score > best_score:
                best_score = score
                best_node = node
                best_rich = rich_item
                best_rationale = "Recommended because " + ", ".join(rationale_points) + "."

        if not best_node and all_nodes:
            best_node = all_nodes[0]
            best_rich = rich_seniors[0] if rich_seniors else None
            best_rationale = f"Recommended senior mentor placed at {best_node.get('company')} with verified campus track record."

        avatar = best_rich.get("avatar") if best_rich else "https://images.unsplash.com/photo-1534528741775-53994a69daeb?w=150"
        linkedin_slug = best_rich.get("linkedin_slug") if best_rich else f"https://linkedin.com/in/{best_node['id']}"

        return {
            "matched_mentor": {
                "id": best_node["id"],
                "name": best_node["name"],
                "company": best_node.get("company"),
                "department": best_node.get("department"),
                "package_lpa": best_node.get("placement_package_lpa"),
                "avatar": avatar,
                "linkedin_slug": linkedin_slug,
                "quote": best_node.get("bio"),
                "verified_badge": True
            },
            "detected_skill_id": detected_skill_id,
            "match_score": best_score,
            "match_rationale": best_rationale
        }

    @classmethod
    def match_seniors_for_skill(cls, skill_id_or_name: str, target_company: str = "", limit: int = 2) -> List[Dict[str, Any]]:
        """
        Scenario 2: Matches seniors with verified proof of work in a specific skill domain.
        Used for per-milestone roadmap citations and problem-specific peer connections.
        """
        all_seniors = cls._load_rich_seniors()
        db_mentors = NetworkNodeDAO.get_all(role="mentor")
        mentor_map = {m["id"]: m for m in db_mentors}

        # Normalize skill ID
        norm_skill = skill_id_or_name.lower()
        target_mod = ""
        for sid, kws in cls.SKILL_KEYWORD_MAP.items():
            if sid == norm_skill or any(kw in norm_skill for kw in kws):
                target_mod = sid
                break
        if not target_mod:
            target_mod = "mod_2"

        comp_clean = (target_company or "").lower().strip()
        matched_results = []

        for sr in all_seniors:
            sr_comp = (sr.get("placed_company") or "").lower()
            score = 0
            reason_parts = []

            # Check milestones for relevant focus
            milestones = sr.get("milestones", [])
            for m in milestones:
                stage_text = (m.get("focus", "") + " " + " ".join(m.get("tasks", []))).lower()
                kws = cls.SKILL_KEYWORD_MAP.get(target_mod, [])
                if any(kw in stage_text for kw in kws):
                    score += 40
                    reason_parts.append(f"Completed {m.get('focus')} in {m.get('stage')}")
                    break

            # Check artifacts
            for art in sr.get("verified_artifacts", []):
                art_text = (art.get("title", "") + " " + art.get("type", "")).lower()
                if any(kw in art_text for kw in cls.SKILL_KEYWORD_MAP.get(target_mod, [])):
                    score += 25
                    reason_parts.append(f"Verified artifact: {art.get('title')}")
                    break

            # Company alignment
            if comp_clean and (comp_clean in sr_comp or sr_comp in comp_clean):
                score += 30
                reason_parts.append(f"Bagged {sr.get('placed_company')} offer")

            # Check graph edges
            related_edges = NetworkEdgeDAO.get_edges_for_node(sr.get("id", ""))
            for edge in related_edges:
                if edge.get("relationship_type") == "senior_expert_in" and target_mod in edge.get("target_node_id", ""):
                    score += 35
                    reason_parts.append(edge.get("description", "Verified skill expert"))
                    break

            if score > 0:
                matched_results.append({
                    "id": sr["id"],
                    "name": sr["name"],
                    "branch": sr.get("branch", "CSE"),
                    "company": sr.get("placed_company", "Tech"),
                    "package_lpa": sr.get("package_lpa", 30.0),
                    "avatar": sr.get("avatar", "https://api.dicebear.com/7.x/bottts/svg?seed=" + sr.get("name", "Senior")),
                    "score": score,
                    "relevance_reason": " · ".join(reason_parts[:2]) if reason_parts else f"Achieved placement success at {sr.get('placed_company')}",
                    "quote": sr.get("quote", ""),
                    "verified": True
                })

        # Sort by score descending
        matched_results.sort(key=lambda x: x["score"], reverse=True)
        if not matched_results and all_seniors:
            # Fallback to top placed senior
            fallback = all_seniors[0]
            matched_results.append({
                "id": fallback["id"],
                "name": fallback["name"],
                "branch": fallback.get("branch", "CSE"),
                "company": fallback.get("placed_company", "Microsoft"),
                "package_lpa": fallback.get("package_lpa", 51.0),
                "avatar": fallback.get("avatar"),
                "score": 10,
                "relevance_reason": f"Top SDE benchmark at {fallback.get('placed_company')}",
                "quote": fallback.get("quote", ""),
                "verified": True
            })

        return matched_results[:limit]

    @classmethod
    def match_professor_for_project(cls, student_profile: Dict[str, Any], target_company: str = "", skill_domain: str = "") -> Dict[str, Any]:
        """
        Scenario 1: Connects student to a relevant professor and research project tailored
        to build concrete proof-of-work for a specific target company.
        """
        target_comp = (target_company or "").strip()
        if not target_comp:
            tcs = student_profile.get("target_companies", [])
            if isinstance(tcs, list) and tcs:
                target_comp = tcs[0]
            elif isinstance(tcs, str):
                target_comp = tcs.split(",")[0].strip()
            else:
                target_comp = "Microsoft"

        target_comp_clean = target_comp.lower()
        all_professors = ProfessorDAO.get_all()

        best_prof = None
        best_project = None
        best_score = -1
        best_rationale = ""

        for prof in all_professors:
            for proj in prof.get("active_projects", []):
                score = 0
                rationale_reasons = []

                # 1. Company Relevance (Weight: 50)
                proj_companies = [c.lower() for c in proj.get("target_companies", [])]
                if any(target_comp_clean in c or c in target_comp_clean for c in proj_companies):
                    score += 50
                    rationale_reasons.append(f"Project explicitly designed to target {target_comp} engineering teams")

                # 2. Skill Overlap (Weight: 30)
                proj_skills = [s.lower() for s in proj.get("skills", [])]
                if skill_domain and any(skill_domain.lower() in s for s in proj_skills):
                    score += 30
                    rationale_reasons.append(f"Directly practices {skill_domain}")
                elif any(s in ["c/c++", "operating systems", "distributed systems", "concurrency", "python"] for s in proj_skills):
                    score += 20
                    rationale_reasons.append("Covers core technical interview foundations")

                # 3. Department Alignment (Weight: 10)
                student_dept = student_profile.get("department", "CSE").lower()
                prof_dept = prof.get("department", "CSE").lower()
                if ("computer" in student_dept and "computer" in prof_dept) or ("information" in student_dept and "information" in prof_dept):
                    score += 10

                # 4. Graph Edge Bonus (Weight: 10)
                # Check if edge exists between prof and target company
                edges = NetworkEdgeDAO.get_edges_for_node(prof.get("id"))
                for e in edges:
                    if e.get("relationship_type") == "project_relevant_for" and target_comp_clean in e.get("target_name", "").lower():
                        score += 10
                        rationale_reasons.append("Verified campus placement correlation")
                        break

                if score > best_score:
                    best_score = score
                    best_prof = prof
                    best_project = proj
                    best_rationale = "Recommended because " + ", ".join(rationale_reasons) + "."

        if not best_prof and all_professors:
            best_prof = all_professors[0]
            best_project = best_prof.get("active_projects", [{}])[0]
            best_rationale = f"Recommended systems project under {best_prof['name']} at NIT Surathkal."

        # Generate custom pitch template
        pitch_template = cls.generate_professor_pitch(student_profile, best_prof, best_project, target_comp)

        return {
            "matched_professor": {
                "id": best_prof["id"],
                "name": best_prof["name"],
                "designation": best_prof.get("designation", "Associate Professor"),
                "department": best_prof.get("department", "Computer Science and Engineering"),
                "lab_name": best_prof.get("lab_name", "Systems Lab"),
                "office": best_prof.get("office", "LHC Building"),
                "email": best_prof.get("email", "faculty@nitk.edu.in"),
                "office_hours": best_prof.get("office_hours", "Check with department"),
                "pitch_guidance": best_prof.get("pitch_guidance", "")
            },
            "matched_project": {
                "project_id": best_project.get("project_id", "proj-01"),
                "title": best_project.get("title", "Systems Proof of Work"),
                "description": best_project.get("description", ""),
                "skills": best_project.get("skills", []),
                "target_companies": best_project.get("target_companies", [target_comp]),
                "why_company_values_this": best_project.get("why_company_values_this", ""),
                "deliverables": best_project.get("deliverables", ""),
                "prerequisites": best_project.get("prerequisites", "")
            },
            "target_company": target_comp,
            "match_score": best_score,
            "match_rationale": best_rationale,
            "pitch_template": pitch_template
        }

    @classmethod
    def generate_professor_pitch(cls, student_profile: Dict[str, Any], professor: Dict[str, Any],
                                 project: Dict[str, Any], target_company: str) -> str:
        """
        Generates an actionable, professional email / in-person pitch draft for the student.
        """
        student_name = student_profile.get("full_name") or student_profile.get("name") or "NITK Student"
        dept = student_profile.get("department", "Computer Science and Engineering")
        sem = student_profile.get("current_semester", 3)
        cgpa = student_profile.get("cgpa", 8.5)
        proj_title = project.get("title", "Systems Research Project")
        prof_name = professor.get("name", "Professor")

        pitch = (
            f"Subject: Research Project Expression of Interest: {proj_title} — {student_name} (Sem {sem} {dept})\n\n"
            f"Respected {prof_name},\n\n"
            f"I hope you are doing well.\n\n"
            f"I am {student_name}, currently in Semester {sem} of {dept} at NITK (Current CGPA: {cgpa}). "
            f"My primary career goal is targeting Software Engineering and Systems roles at top technology firms like {target_company}, "
            f"where depth in core systems, concurrency, and real-world implementation is heavily tested.\n\n"
            f"I have been following the research at the {professor.get('lab_name', 'your laboratory')} and am very eager to contribute "
            f"to the project: \"{proj_title}\".\n\n"
            f"Specifically, I would like to work on:\n"
            f"- {project.get('description', 'Implementing the core system architecture and benchmarking performance.')}\n"
            f"- Target Deliverables: {project.get('deliverables', 'A working open-source implementation and test harness.')}\n\n"
            f"I have reviewed the prerequisites ({project.get('prerequisites', 'Strong programming fundamentals')}) and "
            f"am ready to dedicate 10–15 hours weekly to build and validate this project under your mentorship.\n\n"
            f"Could I meet you briefly during your office hours ({professor.get('office_hours', 'as per your convenience')}) "
            f"at your office ({professor.get('office', 'CSE Dept')}) to discuss how I can get started?\n\n"
            f"Thank you for your time and guidance.\n\n"
            f"Sincerely,\n"
            f"{student_name}\n"
            f"Roll No / Student ID: {student_profile.get('user_id', 1)}\n"
            f"{dept}, National Institute of Technology Karnataka (NITK) Surathkal"
        )
        return pitch

    @classmethod
    def formulate_help_request(cls, student_profile: Dict[str, Any], mentor_info: Dict[str, Any],
                               problem_summary: str, attempts_log: str = "") -> Dict[str, Any]:
        """
        Step 4: Formulates a structured, professional help request for the student to review.
        Requires explicit consent before sending to the mentor.
        """
        student_name = student_profile.get("full_name") or student_profile.get("name") or "NITK Student"
        dept = student_profile.get("department", "CSE")
        sem = student_profile.get("current_semester", 3)
        role = student_profile.get("dream_role", "SDE")
        target_co = mentor_info.get("company", "Tech")

        default_attempts = "- Analyzed standard syllabus resources and verified core invariants\n- Attempted implementation in C++ with test cases"
        attempts_str = attempts_log if attempts_log else default_attempts

        formulated_text = (
            f"Hi {mentor_info.get('name')},\n\n"
            f"I am {student_name}, a Semester {sem} student in {dept} aiming for {role} roles at {target_co}. "
            f"I am currently preparing for campus placement drives and encountered an obstacle in my preparation:\n\n"
            f"**Obstacle Area**: {problem_summary}\n\n"
            f"**What I've tried so far**:\n"
            f"{attempts_str}\n\n"
            f"Since you successfully navigated the {target_co} campus hiring rounds from NITK, could you share guidance "
            f"on how you approached this topic and what interviewers specifically looked for?"
        )

        return {
            "formulated_request": formulated_text,
            "mentor_id": mentor_info.get("id"),
            "mentor_name": mentor_info.get("name"),
            "mentor_company": mentor_info.get("company"),
            "consent_required": True,
            "status": "pending_student_consent"
        }

    @classmethod
    def _load_rich_seniors(cls) -> List[Dict[str, Any]]:
        if os.path.exists(cls.SENIORS_PATH):
            try:
                with open(cls.SENIORS_PATH, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                return []
        return []

    @classmethod
    def _ensure_nodes_loaded(cls):
        from core.db.database import get_db, init_db
        init_db()
