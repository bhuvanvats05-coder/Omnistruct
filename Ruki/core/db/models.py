import os
import json
from datetime import datetime
from core.db.database import get_db

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

class UserDAO:
    @staticmethod
    def create(email, password_hash, full_name, role="student"):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO users (email, password_hash, full_name, role)
            VALUES (?, ?, ?, ?)
        """, (email.strip().lower(), password_hash, full_name.strip(), role))
        user_id = cursor.lastrowid
        conn.commit()
        return UserDAO.get_by_id(user_id)

    @staticmethod
    def get_by_id(user_id):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
        row = cursor.fetchone()
        return dict(row) if row else None

    @staticmethod
    def get_by_email(email):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE email = ?", (email.strip().lower(),))
        row = cursor.fetchone()
        return dict(row) if row else None

    @staticmethod
    def update_last_login(user_id):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("UPDATE users SET last_login = CURRENT_TIMESTAMP WHERE id = ?", (user_id,))
        conn.commit()

class StudentProfileDAO:
    @staticmethod
    def create(user_id, college="NIT Surathkal", department="Computer Science and Engineering",
               current_year=2, current_semester=3, cgpa=None, dream_role="SDE",
               target_companies=None, interests=None, dislikes=None,
               constraints_json=None, weekly_hours=None, onboarding_state="unstarted"):
        conn = get_db()
        cursor = conn.cursor()

        default_weekly_hours = {
            "Monday": 2.5, "Tuesday": 2.0, "Wednesday": 2.5,
            "Thursday": 2.0, "Friday": 3.0, "Saturday": 4.0, "Sunday": 4.0
        }

        cursor.execute("""
            INSERT INTO student_profiles (
                user_id, college, department, current_year, current_semester, cgpa,
                dream_role, target_companies, interests, dislikes, constraints_json,
                weekly_hours, onboarding_state
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            user_id,
            college,
            department,
            current_year,
            current_semester,
            cgpa,
            dream_role,
            json.dumps(target_companies or ["Microsoft", "Amazon", "Google"]),
            json.dumps(interests or ["DSA", "Web Development"]),
            json.dumps(dislikes or []),
            json.dumps(constraints_json or {"exam_period": False, "daily_max_hours": 4}),
            json.dumps(weekly_hours or default_weekly_hours),
            onboarding_state
        ))
        conn.commit()
        return StudentProfileDAO.get_by_user_id(user_id)

    @staticmethod
    def get_by_user_id(user_id):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT sp.*, u.full_name, u.email, u.role
            FROM student_profiles sp
            JOIN users u ON sp.user_id = u.id
            WHERE sp.user_id = ?
        """, (user_id,))
        row = cursor.fetchone()
        if not row:
            return None
        return StudentProfileDAO._deserialize(dict(row))

    @staticmethod
    def update(user_id, **kwargs):
        conn = get_db()
        cursor = conn.cursor()
        allowed_fields = [
            "college", "department", "current_year", "current_semester", "cgpa",
            "dream_role", "target_companies", "interests", "dislikes",
            "constraints_json", "weekly_hours", "onboarding_state"
        ]
        updates = []
        params = []
        for key, val in kwargs.items():
            if key in allowed_fields:
                updates.append(f"{key} = ?")
                if isinstance(val, (dict, list)):
                    params.append(json.dumps(val))
                else:
                    params.append(val)

        if not updates:
            return StudentProfileDAO.get_by_user_id(user_id)

        updates.append("updated_at = CURRENT_TIMESTAMP")
        params.append(user_id)
        query = f"UPDATE student_profiles SET {', '.join(updates)} WHERE user_id = ?"
        cursor.execute(query, params)
        conn.commit()
        return StudentProfileDAO.get_by_user_id(user_id)

    @staticmethod
    def _deserialize(d):
        json_fields = ["target_companies", "interests", "dislikes", "constraints_json", "weekly_hours"]
        for field in json_fields:
            if field in d and isinstance(d[field], str):
                try:
                    d[field] = json.loads(d[field])
                except Exception:
                    pass
        return d

class ResumeDAO:
    @staticmethod
    def create(student_id, filename, original_name, file_path, file_size, mime_type,
               extracted_text="", parsed_skills=None, parsed_projects=None,
               parsed_experience=None, audit_flags=None):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO resumes (
                student_id, filename, original_name, file_path, file_size, mime_type,
                extracted_text, parsed_skills, parsed_projects, parsed_experience, audit_flags
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            student_id,
            filename,
            original_name,
            file_path,
            file_size,
            mime_type,
            extracted_text,
            json.dumps(parsed_skills or []),
            json.dumps(parsed_projects or []),
            json.dumps(parsed_experience or []),
            json.dumps(audit_flags or [])
        ))
        res_id = cursor.lastrowid
        conn.commit()
        return ResumeDAO.get_by_id(res_id)

    @staticmethod
    def get_by_id(resume_id):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM resumes WHERE id = ?", (resume_id,))
        row = cursor.fetchone()
        return ResumeDAO._deserialize(dict(row)) if row else None

    @staticmethod
    def get_latest_by_student_id(student_id):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT * FROM resumes WHERE student_id = ?
            ORDER BY uploaded_at DESC LIMIT 1
        """, (student_id,))
        row = cursor.fetchone()
        return ResumeDAO._deserialize(dict(row)) if row else None

    @staticmethod
    def _deserialize(d):
        for field in ["parsed_skills", "parsed_projects", "parsed_experience", "audit_flags"]:
            if field in d and isinstance(d[field], str):
                try:
                    d[field] = json.loads(d[field])
                except Exception:
                    pass
        return d

class SkillDAO:
    @staticmethod
    def get_all():
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM skills ORDER BY category, name")
        rows = cursor.fetchall()
        return [SkillDAO._deserialize(dict(r)) for r in rows]

    @staticmethod
    def get_by_id(skill_id):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM skills WHERE id = ?", (skill_id,))
        row = cursor.fetchone()
        return SkillDAO._deserialize(dict(row)) if row else None

    @staticmethod
    def _deserialize(d):
        for field in ["prerequisites", "standard_syllabus"]:
            if field in d and isinstance(d[field], str):
                try:
                    d[field] = json.loads(d[field])
                except Exception:
                    pass
        return d

class RoadmapDAO:
    @staticmethod
    def create(student_id, title, target_role, total_hours, status="active"):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("UPDATE roadmaps SET status = 'superseded' WHERE student_id = ? AND status = 'active'", (student_id,))
        cursor.execute("""
            INSERT INTO roadmaps (student_id, title, target_role, total_hours, status)
            VALUES (?, ?, ?, ?, ?)
        """, (student_id, title, target_role, total_hours, status))
        rm_id = cursor.lastrowid
        conn.commit()
        return RoadmapDAO.get_by_id(rm_id)

    @staticmethod
    def get_by_id(roadmap_id):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM roadmaps WHERE id = ?", (roadmap_id,))
        row = cursor.fetchone()
        return dict(row) if row else None

    @staticmethod
    def get_active_by_student_id(student_id):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM roadmaps WHERE student_id = ? AND status = 'active' ORDER BY created_at DESC LIMIT 1", (student_id,))
        row = cursor.fetchone()
        return dict(row) if row else None

class RoadmapMilestoneDAO:
    @staticmethod
    def create(roadmap_id, skill_id, sequence_order, phase_name, weekly_breakdown=None, status="not_started", current_progress_pct=0):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO roadmap_milestones (
                roadmap_id, skill_id, sequence_order, phase_name, weekly_breakdown_json, status, current_progress_pct
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            roadmap_id,
            skill_id,
            sequence_order,
            phase_name,
            json.dumps(weekly_breakdown or []),
            status,
            current_progress_pct
        ))
        m_id = cursor.lastrowid
        conn.commit()
        return RoadmapMilestoneDAO.get_by_id(m_id)

    @staticmethod
    def get_by_id(milestone_id):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM roadmap_milestones WHERE id = ?", (milestone_id,))
        row = cursor.fetchone()
        return RoadmapMilestoneDAO._deserialize(dict(row)) if row else None

    @staticmethod
    def get_by_roadmap_id(roadmap_id):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM roadmap_milestones WHERE roadmap_id = ? ORDER BY sequence_order ASC", (roadmap_id,))
        rows = cursor.fetchall()
        return [RoadmapMilestoneDAO._deserialize(dict(r)) for r in rows]

    @staticmethod
    def update_progress(milestone_id, current_progress_pct, status=None):
        conn = get_db()
        cursor = conn.cursor()
        if status:
            cursor.execute("""
                UPDATE roadmap_milestones
                SET current_progress_pct = ?, status = ?, completed_at = CASE WHEN ? = 'completed' THEN CURRENT_TIMESTAMP ELSE completed_at END
                WHERE id = ?
            """, (current_progress_pct, status, status, milestone_id))
        else:
            cursor.execute("""
                UPDATE roadmap_milestones
                SET current_progress_pct = ?
                WHERE id = ?
            """, (current_progress_pct, milestone_id))
        conn.commit()
        return RoadmapMilestoneDAO.get_by_id(milestone_id)

    @staticmethod
    def _deserialize(d):
        if "weekly_breakdown_json" in d and isinstance(d["weekly_breakdown_json"], str):
            try:
                d["weekly_breakdown"] = json.loads(d["weekly_breakdown_json"])
            except Exception:
                d["weekly_breakdown"] = []
        return d

class EvidenceDAO:
    @staticmethod
    def create(student_id, skill_id, title, artifact_type, evidence_url, verification_tier="unverified", milestone_id=None, feedback=None):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO evidence_submissions (
                student_id, skill_id, title, artifact_type, evidence_url, verification_tier, milestone_id, reviewer_feedback, verified_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
        """, (
            student_id,
            skill_id,
            title,
            artifact_type,
            evidence_url,
            verification_tier,
            milestone_id,
            feedback or f"Verified at tier: {verification_tier}"
        ))
        sub_id = cursor.lastrowid
        conn.commit()
        return EvidenceDAO.get_by_id(sub_id)

    @staticmethod
    def get_by_id(submission_id):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM evidence_submissions WHERE id = ?", (submission_id,))
        row = cursor.fetchone()
        return dict(row) if row else None

    @staticmethod
    def get_by_student_and_skill(student_id, skill_id):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT * FROM evidence_submissions
            WHERE student_id = ? AND skill_id = ?
            ORDER BY created_at DESC
        """, (student_id, skill_id))
        rows = cursor.fetchall()
        return [dict(r) for r in rows]

    @staticmethod
    def get_all_by_student(student_id):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT * FROM evidence_submissions
            WHERE student_id = ?
            ORDER BY created_at DESC
        """, (student_id,))
        rows = cursor.fetchall()
        return [dict(r) for r in rows]

class CareerIndexDAO:
    @staticmethod
    def record_snapshot(student_id, score, tier, percentile_college=85.0, factors_breakdown=None):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO career_index_history (
                student_id, score, tier, percentile_college, factors_breakdown_json
            ) VALUES (?, ?, ?, ?, ?)
        """, (
            student_id,
            score,
            tier,
            percentile_college,
            json.dumps(factors_breakdown or {})
        ))
        hist_id = cursor.lastrowid
        conn.commit()
        return CareerIndexDAO.get_by_id(hist_id)

    @staticmethod
    def get_by_id(history_id):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM career_index_history WHERE id = ?", (history_id,))
        row = cursor.fetchone()
        return CareerIndexDAO._deserialize(dict(row)) if row else None

    @staticmethod
    def get_history(student_id, limit=20):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT * FROM career_index_history
            WHERE student_id = ?
            ORDER BY calculated_at DESC LIMIT ?
        """, (student_id, limit))
        rows = cursor.fetchall()
        return [CareerIndexDAO._deserialize(dict(r)) for r in rows]

    @staticmethod
    def _deserialize(d):
        if "factors_breakdown_json" in d and isinstance(d["factors_breakdown_json"], str):
            try:
                d["factors_breakdown"] = json.loads(d["factors_breakdown_json"])
            except Exception:
                d["factors_breakdown"] = {}
        return d


class NetworkNodeDAO:
    """Data Access Object for student-professor-alumni network nodes."""

    @staticmethod
    def get_all(role=None):
        conn = get_db()
        cursor = conn.cursor()
        if role:
            cursor.execute("SELECT * FROM network_nodes WHERE role = ?", (role,))
        else:
            cursor.execute("SELECT * FROM network_nodes")
        rows = cursor.fetchall()
        return [NetworkNodeDAO._deserialize(dict(r)) for r in rows]

    @staticmethod
    def get_by_id(node_id):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM network_nodes WHERE id = ?", (node_id,))
        row = cursor.fetchone()
        return NetworkNodeDAO._deserialize(dict(row)) if row else None

    @staticmethod
    def search_mentors(query="", company="", skill=""):
        conn = get_db()
        cursor = conn.cursor()
        sql = "SELECT * FROM network_nodes WHERE is_mentor = 1"
        params = []
        if company:
            sql += " AND LOWER(company) LIKE ?"
            params.append(f"%{company.lower()}%")
        if query:
            sql += " AND (LOWER(name) LIKE ? OR LOWER(department) LIKE ? OR LOWER(bio) LIKE ?)"
            params.extend([f"%{query.lower()}%", f"%{query.lower()}%", f"%{query.lower()}%"])
        cursor.execute(sql, params)
        rows = cursor.fetchall()
        nodes = [NetworkNodeDAO._deserialize(dict(r)) for r in rows]
        if skill:
            skill_lower = skill.lower()
            nodes = [n for n in nodes if any(skill_lower in s.lower() for s in n.get("expertise_skills", [])) or skill_lower in n.get("bio", "").lower()]
        return nodes

    @staticmethod
    def _deserialize(d):
        if "expertise_skills" in d and isinstance(d["expertise_skills"], str):
            try:
                d["expertise_skills"] = json.loads(d["expertise_skills"])
            except Exception:
                d["expertise_skills"] = []
        return d


class NetworkEdgeDAO:
    """Data Access Object for multi-role knowledge graph edges (seniors, professors, skills, companies)."""

    @staticmethod
    def create(source_node_id: str, target_node_id: str, relationship_type: str,
               strength: float = 1.0, description: str = None):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO network_edges (source_node_id, target_node_id, relationship_type, strength, description)
            VALUES (?, ?, ?, ?, ?)
        """, (source_node_id, target_node_id, relationship_type, strength, description))
        edge_id = cursor.lastrowid
        conn.commit()
        return NetworkEdgeDAO.get_by_id(edge_id)

    @staticmethod
    def get_by_id(edge_id: int):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM network_edges WHERE id = ?", (edge_id,))
        row = cursor.fetchone()
        return dict(row) if row else None

    @staticmethod
    def get_edges_for_node(node_id: str):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT e.*, 
                   s.name as source_name, s.role as source_role, s.company as source_company,
                   t.name as target_name, t.role as target_role, t.company as target_company
            FROM network_edges e
            JOIN network_nodes s ON e.source_node_id = s.id
            JOIN network_nodes t ON e.target_node_id = t.id
            WHERE e.source_node_id = ? OR e.target_node_id = ?
            ORDER BY e.strength DESC
        """, (node_id, node_id))
        rows = cursor.fetchall()
        return [dict(r) for r in rows]

    @staticmethod
    def get_by_type(relationship_type: str):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT e.*, 
                   s.name as source_name, s.role as source_role,
                   t.name as target_name, t.role as target_role
            FROM network_edges e
            JOIN network_nodes s ON e.source_node_id = s.id
            JOIN network_nodes t ON e.target_node_id = t.id
            WHERE e.relationship_type = ?
            ORDER BY e.strength DESC
        """, (relationship_type,))
        rows = cursor.fetchall()
        return [dict(r) for r in rows]

    @staticmethod
    def get_related_nodes(node_id: str, relationship_type: str = None):
        conn = get_db()
        cursor = conn.cursor()
        if relationship_type:
            cursor.execute("""
                SELECT n.*, e.relationship_type, e.strength, e.description as edge_description
                FROM network_edges e
                JOIN network_nodes n ON (e.target_node_id = n.id AND e.source_node_id = ?)
                                     OR (e.source_node_id = n.id AND e.target_node_id = ?)
                WHERE (e.source_node_id = ? OR e.target_node_id = ?)
                  AND e.relationship_type = ?
                ORDER BY e.strength DESC
            """, (node_id, node_id, node_id, node_id, relationship_type))
        else:
            cursor.execute("""
                SELECT n.*, e.relationship_type, e.strength, e.description as edge_description
                FROM network_edges e
                JOIN network_nodes n ON (e.target_node_id = n.id AND e.source_node_id = ?)
                                     OR (e.source_node_id = n.id AND e.target_node_id = ?)
                WHERE e.source_node_id = ? OR e.target_node_id = ?
                ORDER BY e.strength DESC
            """, (node_id, node_id, node_id, node_id))
        rows = cursor.fetchall()
        return [NetworkNodeDAO._deserialize(dict(r)) for r in rows]

    @staticmethod
    def get_all(limit: int = 150):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT e.*, 
                   s.name as source_name, s.role as source_role,
                   t.name as target_name, t.role as target_role
            FROM network_edges e
            JOIN network_nodes s ON e.source_node_id = s.id
            JOIN network_nodes t ON e.target_node_id = t.id
            LIMIT ?
        """, (limit,))
        rows = cursor.fetchall()
        return [dict(r) for r in rows]


class ProfessorDAO:
    """Data Access Object for verified faculty profiles and research projects."""

    _cached_professors = None

    @classmethod
    def _load_raw_professors(cls):
        if cls._cached_professors is not None:
            return cls._cached_professors
        path = os.path.join(BASE_DIR, "data", "nitk_professors.json")
        if os.path.exists(path):
            try:
                with open(path, "r", encoding="utf-8") as f:
                    cls._cached_professors = json.load(f)
                    return cls._cached_professors
            except Exception:
                pass
        return []

    @classmethod
    def get_all(cls):
        db_profs = NetworkNodeDAO.get_all(role="professor")
        raw_map = {p["id"]: p for p in cls._load_raw_professors()}
        enriched = []
        for p in db_profs:
            raw = raw_map.get(p["id"], {})
            item = dict(p)
            item["designation"] = raw.get("designation", "Faculty")
            item["office"] = raw.get("office", "NITK Surathkal")
            item["email"] = raw.get("email", "nitk.edu.in")
            item["lab_name"] = raw.get("lab_name", p.get("company", "Research Lab"))
            item["research_areas"] = raw.get("research_areas", p.get("expertise_skills", []))
            item["active_projects"] = raw.get("active_projects", [])
            item["office_hours"] = raw.get("office_hours", "Check with department")
            item["pitch_guidance"] = raw.get("pitch_guidance", p.get("bio", ""))
            enriched.append(item)
        return enriched

    @classmethod
    def get_by_id(cls, prof_id: str):
        node = NetworkNodeDAO.get_by_id(prof_id)
        if not node:
            return None
        raw_map = {p["id"]: p for p in cls._load_raw_professors()}
        raw = raw_map.get(prof_id, {})
        item = dict(node)
        item["designation"] = raw.get("designation", "Faculty")
        item["office"] = raw.get("office", "NITK Surathkal")
        item["email"] = raw.get("email", "nitk.edu.in")
        item["lab_name"] = raw.get("lab_name", node.get("company", "Research Lab"))
        item["research_areas"] = raw.get("research_areas", node.get("expertise_skills", []))
        item["active_projects"] = raw.get("active_projects", [])
        item["office_hours"] = raw.get("office_hours", "Check with department")
        item["pitch_guidance"] = raw.get("pitch_guidance", node.get("bio", ""))
        return item

    @classmethod
    def find_by_company(cls, target_company: str):
        """Find professors whose active projects or edges align with target company."""
        comp_clean = target_company.strip().lower()
        all_profs = cls.get_all()
        matching = []
        for prof in all_profs:
            matching_projects = [
                proj for proj in prof.get("active_projects", [])
                if any(comp_clean in tc.lower() for tc in proj.get("target_companies", []))
            ]
            if matching_projects:
                p_copy = dict(prof)
                p_copy["matching_projects"] = matching_projects
                matching.append(p_copy)
        return matching


class HelpRequestDAO:
    """Data Access Object for 6-step escalation and consent-gated help requests."""

    @staticmethod
    def create(student_id: int, skill_id: str, summary: str,
               attempts_log: str = None, matched_mentor_id: str = None,
               match_rationale: str = None, formulated_request: str = None,
               milestone_id: int = None):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO help_requests (
                student_id, skill_id, milestone_id, escalation_step, summary,
                attempts_log, matched_mentor_id, match_rationale, formulated_request,
                student_consent, status
            ) VALUES (?, ?, ?, 4, ?, ?, ?, ?, ?, 0, 'pending_consent')
        """, (
            student_id, skill_id, milestone_id, summary,
            attempts_log, matched_mentor_id, match_rationale, formulated_request
        ))
        req_id = cursor.lastrowid
        conn.commit()
        return HelpRequestDAO.get_by_id(req_id)

    @staticmethod
    def get_by_id(request_id: int):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT hr.*, u.full_name as student_name, u.email as student_email,
                   nn.name as mentor_name, nn.company as mentor_company, nn.placement_package_lpa as mentor_package
            FROM help_requests hr
            LEFT JOIN users u ON hr.student_id = u.id
            LEFT JOIN network_nodes nn ON hr.matched_mentor_id = nn.id
            WHERE hr.id = ?
        """, (request_id,))
        row = cursor.fetchone()
        return dict(row) if row else None

    @staticmethod
    def grant_consent(request_id: int):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE help_requests
            SET student_consent = 1,
                escalation_step = 5,
                status = 'dispatched_to_mentor'
            WHERE id = ?
        """, (request_id,))
        conn.commit()
        return HelpRequestDAO.get_by_id(request_id)

    @staticmethod
    def submit_mentor_response(request_id: int, mentor_response: str, direct_connect_url: str = None):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE help_requests
            SET mentor_response = ?,
                direct_connect_url = ?,
                escalation_step = 6,
                status = 'resolved'
            WHERE id = ?
        """, (mentor_response, direct_connect_url, request_id))
        conn.commit()
        return HelpRequestDAO.get_by_id(request_id)

    @staticmethod
    def get_by_student(student_id: int):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT hr.*, nn.name as mentor_name, nn.company as mentor_company, nn.placement_package_lpa as mentor_package
            FROM help_requests hr
            LEFT JOIN network_nodes nn ON hr.matched_mentor_id = nn.id
            WHERE hr.student_id = ?
            ORDER BY hr.created_at DESC
        """, (student_id,))
        rows = cursor.fetchall()
        return [dict(r) for r in rows]

    @staticmethod
    def get_by_mentor(mentor_id: str):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT hr.*, u.full_name as student_name, u.email as student_email
            FROM help_requests hr
            LEFT JOIN users u ON hr.student_id = u.id
            WHERE hr.matched_mentor_id = ?
            ORDER BY hr.created_at DESC
        """, (mentor_id,))
        rows = cursor.fetchall()
        return [dict(r) for r in rows]

    @staticmethod
    def get_all_requests():
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT hr.*, u.full_name as student_name, nn.name as mentor_name, nn.company as mentor_company
            FROM help_requests hr
            LEFT JOIN users u ON hr.student_id = u.id
            LEFT JOIN network_nodes nn ON hr.matched_mentor_id = nn.id
            ORDER BY hr.created_at DESC
        """)
        rows = cursor.fetchall()
        return [dict(r) for r in rows]




