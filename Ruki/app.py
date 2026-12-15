import os
import json
import datetime
from flask import Flask, request, jsonify, render_template, send_from_directory
from werkzeug.utils import secure_filename

try:
    from flask_cors import CORS
    has_cors = True
except ImportError:
    has_cors = False

from core.db.database import init_db, close_db
from core.db.models import (
    UserDAO, StudentProfileDAO, ResumeDAO, SkillDAO, RoadmapDAO,
    RoadmapMilestoneDAO, EvidenceDAO, CareerIndexDAO, NetworkNodeDAO, HelpRequestDAO,
    NetworkEdgeDAO, ProfessorDAO
)
from core.auth.service import register_user, login_user, require_auth, get_optional_auth
from core.ai.onboarding_agent import OnboardingAgent
from core.ai.resume_parser import ResumeParser
from core.ai.skill_gap_engine import SkillGapEngine
from core.ai.roadmap_agent import RoadmapAgent
from core.ai.skill_card_generator import SkillCardGenerator
from core.ai.learning_assistant import SkillAwareAssistant
from core.ai.network_matcher import NetworkMatcher
from core.ai.problem_triage import ProblemTriageEngine
from core.evidence.service import EvidenceService

from core.classifier import QueryClassifier
from core.strategic_advisor import StrategicAdvisor
from core.adaptive_planner import AdaptiveWeeklyPlanner
from core.career_index import CareerIndexEngine
from core.reality_check import RealityCheckEngine
from core.mock_interviewer import MockInterviewer

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")

app = Flask(__name__, template_folder="templates", static_folder="static")
if has_cors:
    CORS(app)

@app.after_request
def add_cors_headers(response):
    response.headers['Access-Control-Allow-Origin'] = '*'
    response.headers['Access-Control-Allow-Headers'] = 'Content-Type,Authorization'
    response.headers['Access-Control-Allow-Methods'] = 'GET,PUT,POST,DELETE,OPTIONS'
    return response

@app.teardown_appcontext
def teardown_db(exception):
    close_db(exception)

# Initialize database schema and seeds on startup
with app.app_context():
    init_db()

# Initialize Core AI Engines
advisor = StrategicAdvisor()
reality_engine = RealityCheckEngine()
mock_interviewer = MockInterviewer()

# In-memory session state for demo/unauthenticated backward compatibility
active_student = {
    "name": "Bhanu",
    "college": "NIT Surathkal",
    "branch": "Computer Science and Engineering",
    "year": 2,
    "semester": 3,
    "dream_role": "SDE (Software Development Engineer)",
    "target_company": "Microsoft",
    "leetcode_solved": 75,
    "projects_count": 1,
    "weekly_hours": {
        "Monday": 2.5,
        "Tuesday": 2.0,
        "Wednesday": 2.5,
        "Thursday": 2.0,
        "Friday": 3.0,
        "Saturday": 4.0,
        "Sunday": 4.0
    },
    "verified_skills": ["C++", "DSA", "Git", "OOP"],
    "completed_task_ids": ["mod_1_t0", "mod_1_t1"],
    "total_roadmap_tasks": 28,
    "weekly_active_days": 5,
    "active_weeks_streak": 4,
    "artifacts": [
        {
            "id": "art-1",
            "title": "Interactive Algo Visualizer",
            "type": "deployed_project",
            "url": "https://github.com/bhanu/algo-visualizer",
            "verification_tier": "artifact_verified"
        },
        {
            "id": "art-2",
            "title": "LeetCode Profile (75 Solved)",
            "type": "leetcode_milestone",
            "solved_count": 75,
            "verification_tier": "artifact_verified"
        }
    ],
    "selected_roadmap_id": "roadmap-nitk-standard-sde"
}

# ----------------- Core Views & Health -----------------

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "healthy", "service": "rukie-career-copilot"})

# ----------------- Phase 1: Authentication Endpoints -----------------

@app.route("/api/auth/register", methods=["POST"])
def auth_register():
    data = request.json or {}
    email = data.get("email")
    password = data.get("password")
    full_name = data.get("full_name")
    role = data.get("role", "student")

    success, msg, result = register_user(email, password, full_name, role)
    if not success:
        return jsonify({"status": "error", "message": msg}), 400
    return jsonify({"status": "success", "message": msg, **result}), 201

@app.route("/api/auth/login", methods=["POST"])
def auth_login():
    data = request.json or {}
    email = data.get("email")
    password = data.get("password")

    success, msg, result = login_user(email, password)
    if not success:
        return jsonify({"status": "error", "message": msg}), 401
    return jsonify({"status": "success", "message": msg, **result})

@app.route("/api/auth/me", methods=["GET"])
@require_auth()
def auth_me():
    user = {k: v for k, v in request.current_user.items() if k != "password_hash"}
    return jsonify({
        "status": "success",
        "user": user,
        "profile": request.current_profile
    })

# ----------------- Phase 1: Conversational Onboarding & Resume Upload -----------------

@app.route("/api/onboarding/chat", methods=["POST"])
def onboarding_chat():
    data = request.json or {}
    message = data.get("message", "").strip()
    if not message:
        return jsonify({"status": "error", "message": "Message cannot be empty"}), 400

    user, profile = get_optional_auth()
    student_id = user["id"] if user else data.get("student_id", 1)
    student_name = user["full_name"] if user else data.get("student_name", active_student.get("name", "Student"))

    res = OnboardingAgent.process_message(student_id=student_id, message=message, student_name=student_name)
    return jsonify({"status": "success", **res})

@app.route("/api/onboarding/upload-resume", methods=["POST"])
def upload_resume():
    user, profile = get_optional_auth()
    student_id = user["id"] if user else 1

    upload_dir = os.path.join(BASE_DIR, "data", "uploads")
    os.makedirs(upload_dir, exist_ok=True)

    if "resume" in request.files:
        file = request.files["resume"]
        if not file or file.filename == "":
            return jsonify({"status": "error", "message": "No file selected"}), 400

        orig_filename = file.filename
        safe_name = secure_filename(orig_filename)
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        final_filename = f"{student_id}_{timestamp}_{safe_name}"
        save_path = os.path.join(upload_dir, final_filename)
        file.save(save_path)

        file_size = os.path.getsize(save_path)
        mime_type = file.content_type or "application/octet-stream"
        raw_text = ResumeParser.extract_text_from_file(save_path)
    else:
        data = request.json or {}
        raw_text = data.get("text", "")
        if not raw_text:
            return jsonify({"status": "error", "message": "No resume file or text provided"}), 400
        orig_filename = data.get("filename", "resume.txt")
        safe_name = secure_filename(orig_filename)
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        final_filename = f"{student_id}_{timestamp}_{safe_name}"
        save_path = os.path.join(upload_dir, final_filename)
        with open(save_path, "w", encoding="utf-8") as f:
            f.write(raw_text)
        file_size = len(raw_text.encode("utf-8"))
        mime_type = "text/plain"

    target_role = profile.get("dream_role", "SDE") if profile else "SDE"
    parsed = ResumeParser.parse_resume(raw_text, student_target_role=target_role)

    # Save record to resumes database
    resume_record = ResumeDAO.create(
        student_id=student_id,
        filename=final_filename,
        original_name=orig_filename,
        file_path=save_path,
        file_size=file_size,
        mime_type=mime_type,
        extracted_text=raw_text,
        parsed_skills=parsed["skills"],
        parsed_projects=parsed["projects"],
        parsed_experience=parsed["experience"],
        audit_flags=parsed["audit_flags"]
    )

    # Incorporate findings into student onboarding session & persistent profile
    updated_session = OnboardingAgent.incorporate_resume_data(student_id, parsed)

    return jsonify({
        "status": "success",
        "message": f"Resume '{orig_filename}' parsed and audited successfully.",
        "resume_id": resume_record["id"],
        "education": parsed["education"],
        "skills": parsed["skills"],
        "projects": parsed["projects"],
        "evidence_links": parsed["evidence_links"],
        "audit_flags": parsed["audit_flags"],
        "updated_stage": updated_session["current_stage"]
    })

# ----------------- Phase 1: Persistent Student Profile CRUD -----------------

@app.route("/api/student/profile", methods=["GET"])
def get_student_profile():
    user, profile = get_optional_auth()
    if profile:
        return jsonify({"status": "success", "profile": profile})
    return jsonify({"status": "success", "profile": active_student})

@app.route("/api/student/profile", methods=["PUT"])
def update_student_profile():
    data = request.json or {}
    user, profile = get_optional_auth()
    if user and user.get("role") == "student":
        updated = StudentProfileDAO.update(user["id"], **data)
        return jsonify({"status": "success", "message": "Profile updated successfully", "profile": updated})

    # Legacy demo mode fallback
    for key, val in data.items():
        if key in active_student:
            active_student[key] = val
    return jsonify({"status": "success", "message": "Demo profile updated", "profile": active_student})

@app.route("/api/onboard", methods=["POST"])
def onboard():
    return update_student_profile()

# ----------------- Phase 2: Network-Aware Roadmap Engine -----------------

@app.route("/api/roadmap/diagnostic", methods=["GET"])
def get_roadmap_diagnostic():
    user, profile = get_optional_auth()
    target_prof = profile if profile else active_student
    gaps = SkillGapEngine.diagnose_gaps(target_prof)
    return jsonify({"status": "success", "diagnostic": gaps})

@app.route("/api/roadmap/generate", methods=["POST"])
def generate_roadmap():
    user, profile = get_optional_auth()
    target_prof = profile if profile else active_student
    student_id = user["id"] if user else 1

    roadmap_data = RoadmapAgent.generate_roadmap(target_prof)

    # Persist in SQLite
    created_rm = RoadmapDAO.create(
        student_id=student_id,
        title=roadmap_data["title"],
        target_role=roadmap_data["target_role"],
        total_hours=roadmap_data["total_hours"],
        status="active"
    )

    persisted_milestones = []
    for m in roadmap_data["milestones"]:
        pm = RoadmapMilestoneDAO.create(
            roadmap_id=created_rm["id"],
            skill_id=m["skill_id"],
            sequence_order=m["sequence_order"],
            phase_name=m["phase_name"],
            weekly_breakdown=m["weekly_breakdown"],
            status=m["status"],
            current_progress_pct=m["current_progress_pct"]
        )
        m["id"] = pm["id"]
        persisted_milestones.append(m)

    roadmap_data["id"] = created_rm["id"]
    roadmap_data["milestones"] = persisted_milestones

    return jsonify({"status": "success", "roadmap": roadmap_data})

@app.route("/api/roadmap/current", methods=["GET"])
def get_current_roadmap():
    user, profile = get_optional_auth()
    target_prof = profile if profile else active_student
    student_id = user["id"] if user else 1

    existing_rm = RoadmapDAO.get_active_by_student_id(student_id)
    if existing_rm:
        milestones = RoadmapMilestoneDAO.get_by_roadmap_id(existing_rm["id"])
        roadmap_data = {
            "id": existing_rm["id"],
            "title": existing_rm["title"],
            "target_role": existing_rm["target_role"],
            "total_hours": existing_rm["total_hours"],
            "status": existing_rm["status"],
            "milestones": milestones
        }
        return jsonify({"status": "success", "roadmap": roadmap_data})

    # Generate on-demand if no active roadmap exists
    roadmap_data = RoadmapAgent.generate_roadmap(target_prof)
    created_rm = RoadmapDAO.create(
        student_id=student_id,
        title=roadmap_data["title"],
        target_role=roadmap_data["target_role"],
        total_hours=roadmap_data["total_hours"],
        status="active"
    )
    for m in roadmap_data["milestones"]:
        pm = RoadmapMilestoneDAO.create(
            roadmap_id=created_rm["id"],
            skill_id=m["skill_id"],
            sequence_order=m["sequence_order"],
            phase_name=m["phase_name"],
            weekly_breakdown=m["weekly_breakdown"],
            status=m["status"],
            current_progress_pct=m["current_progress_pct"]
        )
        m["id"] = pm["id"]
    roadmap_data["id"] = created_rm["id"]
    return jsonify({"status": "success", "roadmap": roadmap_data})

@app.route("/api/roadmap/recalibrate", methods=["PUT"])
def recalibrate_roadmap():
    user, profile = get_optional_auth()
    target_prof = profile if profile else active_student
    student_id = user["id"] if user else 1

    roadmap_data = RoadmapAgent.generate_roadmap(target_prof)
    created_rm = RoadmapDAO.create(
        student_id=student_id,
        title=roadmap_data["title"],
        target_role=roadmap_data["target_role"],
        total_hours=roadmap_data["total_hours"],
        status="active"
    )
    for m in roadmap_data["milestones"]:
        pm = RoadmapMilestoneDAO.create(
            roadmap_id=created_rm["id"],
            skill_id=m["skill_id"],
            sequence_order=m["sequence_order"],
            phase_name=m["phase_name"],
            weekly_breakdown=m["weekly_breakdown"],
            status=m["status"],
            current_progress_pct=m["current_progress_pct"]
        )
        m["id"] = pm["id"]
    roadmap_data["id"] = created_rm["id"]
    return jsonify({"status": "success", "message": "Roadmap successfully recalibrated", "roadmap": roadmap_data})

@app.route("/api/roadmap/milestone/<int:milestone_id>", methods=["PUT"])
def update_milestone_progress(milestone_id):
    data = request.json or {}
    progress = data.get("current_progress_pct", 0)
    status = data.get("status")
    updated = RoadmapMilestoneDAO.update_progress(milestone_id, progress, status=status)
    if not updated:
        return jsonify({"status": "error", "message": "Milestone not found"}), 404
    return jsonify({"status": "success", "milestone": updated})

# ----------------- Phase 3: Skill Workspace, Evidence & CareerIndex -----------------

@app.route("/api/skills/recommend-next", methods=["GET"])
def recommend_next_skill():
    user, profile = get_optional_auth()
    target_prof = profile if profile else active_student
    student_id = user["id"] if user else 1

    card_res = SkillCardGenerator.get_next_skill_card(student_id, target_prof)
    return jsonify({"status": "success", **card_res})

@app.route("/api/skills/<skill_id>/workspace", methods=["GET"])
def get_skill_workspace(skill_id):
    user, profile = get_optional_auth()
    target_prof = profile if profile else active_student
    student_id = user["id"] if user else 1

    skill = SkillDAO.get_by_id(skill_id)
    if not skill:
        skill = {
            "id": skill_id,
            "name": skill_id.replace("mod_", "Module ").replace("_", " ").title(),
            "category": "DSA",
            "description": f"Mastery of {skill_id}",
            "why_it_matters": "Core competency tested in campus technical drives.",
            "prerequisites": [],
            "estimated_hours": 30,
            "standard_syllabus": []
        }

    # Fetch milestone status if active roadmap exists
    milestone = None
    active_rm = RoadmapDAO.get_active_by_student_id(student_id)
    if active_rm:
        milestones = RoadmapMilestoneDAO.get_by_roadmap_id(active_rm["id"])
        for m in milestones:
            if m.get("skill_id") == skill_id:
                milestone = m
                break

    # Build or fetch 4-week structure
    weekly_breakdown = milestone.get("weekly_breakdown") if milestone else None
    if not weekly_breakdown and skill.get("standard_syllabus"):
        weekly_breakdown = skill["standard_syllabus"]
    if not weekly_breakdown:
        weekly_breakdown = [
            {"week_number": 1, "title": f"Week 1: Core Foundations of {skill['name']}", "tasks": ["Study core theory & concepts", "Implement fundamental templates", "Solve 10 warm-up exercises"], "completion_criteria": "80% accuracy on basic problems"},
            {"week_number": 2, "title": f"Week 2: Intermediate Problem Solving", "tasks": ["Solve 15 standard pattern problems", "Study time and space complexity tradeoffs", "Identify common edge cases"], "completion_criteria": "15 medium problems completed"},
            {"week_number": 3, "title": f"Week 3: Advanced Challenges & Timed Mock", "tasks": ["Timed OA mock simulation", "Optimize space and runtime complexities", "Mock interview practice"], "completion_criteria": "Score >= 75% on timed mock"},
            {"week_number": 4, "title": f"Week 4: Proof-of-Work Project & Evaluation", "tasks": ["Build mini-project demonstrating competency", "Publish clean repository with README and tests", "Submit evidence link for verification"], "completion_criteria": "Verified code repository or deployed demo"}
        ]

    # Fetch submitted evidence for this skill
    evidence_list = EvidenceDAO.get_by_student_and_skill(student_id, skill_id)

    # Curated resources
    resources = SkillCardGenerator._get_curated_resources(skill["name"])

    return jsonify({
        "status": "success",
        "skill": skill,
        "milestone": milestone,
        "weekly_structure": weekly_breakdown,
        "evidence_submissions": evidence_list,
        "recommended_resources": resources
    })

@app.route("/api/skills/<skill_id>/submit-evidence", methods=["POST"])
def submit_skill_evidence(skill_id):
    user, profile = get_optional_auth()
    target_prof = profile if profile else active_student
    student_id = user["id"] if user else 1

    data = request.json or {}
    title = data.get("title", f"{skill_id} Proof of Work")
    artifact_type = data.get("artifact_type", "deployed_project")
    evidence_url = data.get("evidence_url", "")
    milestone_id = data.get("milestone_id")

    result = EvidenceService.submit_and_verify(
        student_id=student_id,
        skill_id=skill_id,
        title=title,
        artifact_type=artifact_type,
        evidence_url=evidence_url,
        milestone_id=milestone_id,
        student_profile=target_prof
    )

    if not user:
        active_student["artifacts"].append({
            "id": f"art-{len(active_student['artifacts']) + 1}",
            "title": title,
            "type": artifact_type,
            "url": evidence_url,
            "verification_tier": result["submission"]["verification_tier"]
        })
        if skill_id not in active_student["verified_skills"]:
            active_student["verified_skills"].append(skill_id)

    return jsonify({
        "status": "success",
        "message": f"Evidence '{title}' submitted and verified at tier: {result['submission']['verification_tier']}",
        **result
    })

# ----------------- Phase 4: Skill-Aware Learning Assistant -----------------

@app.route("/api/skills/<skill_id>/ask-assistant", methods=["POST"])
def ask_skill_assistant(skill_id):
    user, profile = get_optional_auth()
    target_prof = profile if profile else active_student
    student_id = user["id"] if user else 1

    data = request.json or {}
    query = data.get("query", "")
    code_snippet = data.get("code_snippet", "")
    current_week = data.get("current_week", 1)

    response = SkillAwareAssistant.answer_query(
        student_id=student_id,
        skill_id=skill_id,
        query=query,
        code_snippet=code_snippet,
        current_week=current_week,
        student_profile=target_prof
    )
    return jsonify({"status": "success", "tutor_response": response})

@app.route("/api/career-index/history", methods=["GET"])
def get_career_index_history():
    user, profile = get_optional_auth()
    target_prof = profile if profile else active_student
    student_id = user["id"] if user else 1

    history = CareerIndexDAO.get_history(student_id)
    if not history:
        current_ci = CareerIndexEngine.calculate_index(target_prof)
        snap = CareerIndexDAO.record_snapshot(
            student_id=student_id,
            score=current_ci["career_index_score"],
            tier=current_ci["readiness_tier"],
            percentile_college=85.0,
            factors_breakdown=current_ci["breakdown"]
        )
        history = [snap]

    return jsonify({"status": "success", "history": history})

# ----------------- Phase 5: Multi-Role Network & 6-Step Escalation -----------------

@app.route("/api/network/nodes", methods=["GET"])
def get_network_nodes():
    role = request.args.get("role")
    query = request.args.get("query", "")
    company = request.args.get("company", "")
    skill = request.args.get("skill", "")
    if query or company or skill:
        nodes = NetworkNodeDAO.search_mentors(query=query, company=company, skill=skill)
    else:
        nodes = NetworkNodeDAO.get_all(role=role)
    return jsonify({"status": "success", "nodes": nodes, "count": len(nodes)})

@app.route("/api/network/match", methods=["GET"])
def get_network_match():
    user, profile = get_optional_auth()
    target_prof = profile if profile else active_student
    query = request.args.get("query", "")
    target_company = request.args.get("company", "")
    skill_id = request.args.get("skill_id", "")

    match_result = NetworkMatcher.match_mentor(
        student_profile=target_prof,
        skill_id=skill_id,
        query=query,
        target_company=target_company
    )
    return jsonify({"status": "success", **match_result})

@app.route("/api/network/professors", methods=["GET"])
def get_network_professors():
    """Returns verified NITK professors with active research projects and company relevance."""
    company = request.args.get("company", "").strip()
    if company:
        profs = ProfessorDAO.find_by_company(company)
    else:
        profs = ProfessorDAO.get_all()
    return jsonify({"status": "success", "professors": profs, "count": len(profs)})

@app.route("/api/network/professors/<prof_id>", methods=["GET"])
def get_professor_details(prof_id):
    """Returns rich details of a specific professor."""
    prof = ProfessorDAO.get_by_id(prof_id)
    if not prof:
        return jsonify({"status": "error", "message": "Professor not found"}), 404
    return jsonify({"status": "success", "professor": prof})

@app.route("/api/network/match-professor", methods=["GET"])
def match_professor():
    """
    Scenario 1: Matches student to a relevant professor and research project tailored
    to build proof-of-work for a specific target company.
    """
    user, profile = get_optional_auth()
    target_prof = profile if profile else active_student
    target_company = request.args.get("company", "").strip()
    skill_domain = request.args.get("skill", "").strip()

    result = NetworkMatcher.match_professor_for_project(
        student_profile=target_prof,
        target_company=target_company,
        skill_domain=skill_domain
    )
    return jsonify({"status": "success", **result})

@app.route("/api/network/match-seniors-for-skill", methods=["GET"])
def match_seniors_for_skill_route():
    """
    Scenario 2: Matches seniors with verified proof of work in a specific skill domain.
    """
    skill_id = request.args.get("skill_id", "mod_2")
    company = request.args.get("company", "")
    limit = int(request.args.get("limit", 2))

    seniors = NetworkMatcher.match_seniors_for_skill(
        skill_id_or_name=skill_id,
        target_company=company,
        limit=limit
    )
    return jsonify({"status": "success", "skill_id": skill_id, "seniors": seniors, "count": len(seniors)})

@app.route("/api/network/edges", methods=["GET"])
def get_network_edges():
    """Returns graph edges connecting seniors, professors, companies, and skills."""
    node_id = request.args.get("node_id")
    rel_type = request.args.get("type")
    limit = int(request.args.get("limit", 150))

    if node_id:
        edges = NetworkEdgeDAO.get_edges_for_node(node_id)
    elif rel_type:
        edges = NetworkEdgeDAO.get_by_type(rel_type)
    else:
        edges = NetworkEdgeDAO.get_all(limit=limit)
    return jsonify({"status": "success", "edges": edges, "count": len(edges)})

@app.route("/api/network/pitch-professor", methods=["POST"])
def pitch_professor_route():
    """Generates an email pitch draft for a specific professor project."""
    user, profile = get_optional_auth()
    target_prof = profile if profile else active_student
    data = request.json or {}
    prof_id = data.get("professor_id")
    proj_id = data.get("project_id")
    target_company = data.get("target_company", "Microsoft")

    prof = ProfessorDAO.get_by_id(prof_id)
    if not prof:
        return jsonify({"status": "error", "message": "Professor not found"}), 404

    # Find project
    matched_proj = next((p for p in prof.get("active_projects", []) if p.get("project_id") == proj_id), None)
    if not matched_proj and prof.get("active_projects"):
        matched_proj = prof["active_projects"][0]

    pitch = NetworkMatcher.generate_professor_pitch(
        student_profile=target_prof,
        professor=prof,
        project=matched_proj or {},
        target_company=target_company
    )

    return jsonify({
        "status": "success",
        "professor": prof,
        "project": matched_proj,
        "pitch_template": pitch
    })

@app.route("/api/escalation/triage", methods=["POST"])
def triage_escalation():
    user, profile = get_optional_auth()
    target_prof = profile if profile else active_student
    student_id = user["id"] if user else 1

    data = request.json or {}
    query = data.get("query", "")
    code_snippet = data.get("code_snippet", "")

    result = ProblemTriageEngine.process_student_query(
        student_id=student_id,
        query=query,
        code_snippet=code_snippet,
        student_profile=target_prof
    )
    return jsonify({"status": "success", **result})

@app.route("/api/escalation/consent/<int:request_id>", methods=["POST"])
def grant_escalation_consent(request_id):
    result = ProblemTriageEngine.grant_consent_and_dispatch(request_id)
    return jsonify({"status": "success", **result})

@app.route("/api/escalation/my-requests", methods=["GET"])
def get_my_escalation_requests():
    user, profile = get_optional_auth()
    student_id = user["id"] if user else 1
    requests_list = HelpRequestDAO.get_by_student(student_id)
    return jsonify({"status": "success", "requests": requests_list})

@app.route("/api/mentor/requests", methods=["GET"])
def get_mentor_requests():
    mentor_id = request.args.get("mentor_id") or "sr-nitk-01"
    requests_list = HelpRequestDAO.get_by_mentor(mentor_id)
    if not requests_list:
        all_reqs = HelpRequestDAO.get_all_requests()
        requests_list = [r for r in all_reqs if r.get("status") in ["dispatched_to_mentor", "resolved"]]
    return jsonify({"status": "success", "mentor_id": mentor_id, "requests": requests_list})

@app.route("/api/mentor/requests/<int:request_id>/respond", methods=["POST"])
def mentor_respond(request_id):
    data = request.json or {}
    advice_text = data.get("advice", "")
    direct_connect_url = data.get("direct_connect_url", "https://teams.microsoft.com/l/chat")
    result = ProblemTriageEngine.mentor_submit_advice(
        request_id=request_id,
        advice_text=advice_text,
        direct_connect_url=direct_connect_url
    )
    return jsonify({"status": "success", **result})

@app.route("/api/admin/network-overview", methods=["GET"])
def get_admin_network_overview():
    nodes = NetworkNodeDAO.get_all()
    requests_list = HelpRequestDAO.get_all_requests()
    skills = SkillDAO.get_all()

    resolved_count = sum(1 for r in requests_list if r.get("status") == "resolved")
    pending_count = sum(1 for r in requests_list if r.get("status") == "pending_consent")
    dispatched_count = sum(1 for r in requests_list if r.get("status") == "dispatched_to_mentor")

    return jsonify({
        "status": "success",
        "overview": {
            "total_network_nodes": len(nodes),
            "total_skills_catalog": len(skills),
            "total_help_requests": len(requests_list),
            "resolved_requests": resolved_count,
            "dispatched_requests": dispatched_count,
            "pending_consent_requests": pending_count,
            "resolution_rate_pct": round((resolved_count / max(1, len(requests_list))) * 100, 1)
        }
    })

# ----------------- Existing Core Platform Routes -----------------

@app.route("/api/reality-check", methods=["GET"])
def get_reality_check():
    user, profile = get_optional_auth()
    target_prof = profile if profile else active_student
    analysis = reality_engine.analyze_student_standing(target_prof)
    return jsonify({"status": "success", "reality_check": analysis})

@app.route("/api/roadmaps", methods=["GET"])
def get_roadmaps():
    roadmaps_path = os.path.join(DATA_DIR, "sde_roadmaps.json")
    with open(roadmaps_path, "r", encoding="utf-8") as f:
        roadmaps = json.load(f)
    return jsonify({"status": "success", "roadmaps": roadmaps, "selected_id": active_student.get("selected_roadmap_id")})

@app.route("/api/skills", methods=["GET"])
def get_skills():
    skills = SkillDAO.get_all()
    return jsonify({"status": "success", "skills": skills})

@app.route("/api/planner", methods=["GET"])
def get_planner():
    roadmaps_path = os.path.join(DATA_DIR, "sde_roadmaps.json")
    with open(roadmaps_path, "r", encoding="utf-8") as f:
        roadmaps = json.load(f)

    selected_rm = next((r for r in roadmaps if r["id"] == active_student.get("selected_roadmap_id")), roadmaps[0])
    planner = AdaptiveWeeklyPlanner(weekly_hours=active_student.get("weekly_hours"))
    schedule = planner.generate_schedule(selected_rm, completed_task_ids=active_student.get("completed_task_ids"))
    return jsonify({"status": "success", "schedule": schedule})

@app.route("/api/planner/heal", methods=["POST"])
def heal_planner():
    roadmaps_path = os.path.join(DATA_DIR, "sde_roadmaps.json")
    with open(roadmaps_path, "r", encoding="utf-8") as f:
        roadmaps = json.load(f)

    selected_rm = next((r for r in roadmaps if r["id"] == active_student.get("selected_roadmap_id")), roadmaps[0])
    planner = AdaptiveWeeklyPlanner(weekly_hours=active_student.get("weekly_hours"))
    current_schedule = planner.generate_schedule(selected_rm, completed_task_ids=active_student.get("completed_task_ids"))

    missed_ids = request.json.get("missed_task_ids") if request.json else []
    if not missed_ids and current_schedule["daily_schedule"]:
        missed_ids = [t["task_id"] for t in current_schedule["daily_schedule"][0]["tasks"][:2]]

    healed = planner.self_heal_plan(current_schedule, missed_task_ids=missed_ids)
    return jsonify({"status": "success", "healed_plan": healed})

@app.route("/api/ask", methods=["POST"])
def ask_question():
    data = request.json or {}
    query = data.get("query", "").strip()
    code_snippet = data.get("code_snippet", "").strip()
    if not query:
        return jsonify({"status": "error", "message": "Query cannot be empty"}), 400

    user, profile = get_optional_auth()
    target_prof = profile if profile else active_student
    student_id = user["id"] if user else 1

    triage_res = ProblemTriageEngine.process_student_query(
        student_id=student_id,
        query=query,
        code_snippet=code_snippet,
        student_profile=target_prof
    )
    if triage_res.get("resolution_type") == "direct_automated_solution":
        return jsonify({"status": "success", "result": triage_res["result"]})
    return jsonify({"status": "success", "result": triage_res})

@app.route("/api/career-index", methods=["GET"])
def get_career_index():
    user, profile = get_optional_auth()
    target_prof = profile if profile else active_student
    index_data = CareerIndexEngine.calculate_index(target_prof)
    return jsonify({"status": "success", "career_index": index_data})

@app.route("/api/verify-artifact", methods=["POST"])
def verify_artifact():
    data = request.json or {}
    title = data.get("title", "GitHub Project")
    art_type = data.get("type", "deployed_project")
    url = data.get("url", "https://github.com/student/new-repo")
    tier = data.get("tier", "artifact_verified")

    new_artifact = {
        "id": f"art-{len(active_student['artifacts']) + 1}",
        "title": title,
        "type": art_type,
        "url": url,
        "verification_tier": tier
    }
    active_student["artifacts"].append(new_artifact)
    active_student["total_roadmap_tasks"] = max(active_student["total_roadmap_tasks"], len(active_student["artifacts"]) + 10)

    # Re-calculate Career Index
    new_index = CareerIndexEngine.calculate_index(active_student)
    return jsonify({
        "status": "success",
        "message": f"Artifact '{title}' successfully verified at tier: {tier}!",
        "new_career_index": new_index
    })

@app.route("/api/senior-journeys", methods=["GET"])
def get_senior_journeys():
    journeys_path = os.path.join(DATA_DIR, "nitk_senior_journeys.json")
    with open(journeys_path, "r", encoding="utf-8") as f:
        journeys = json.load(f)
    return jsonify({"status": "success", "journeys": journeys})

@app.route("/api/opportunities", methods=["GET"])
def get_opportunities():
    opps_path = os.path.join(DATA_DIR, "opportunities_calendar.json")
    with open(opps_path, "r", encoding="utf-8") as f:
        opps = json.load(f)
    return jsonify({"status": "success", "opportunities": opps})

@app.route("/api/mock/companies", methods=["GET"])
def get_mock_companies():
    companies = mock_interviewer.get_supported_companies()
    return jsonify({"status": "success", "companies": companies})

@app.route("/api/mock/start", methods=["GET"])
def start_mock():
    company = request.args.get("company", "Microsoft")
    session = mock_interviewer.start_interview_session(company)
    return jsonify({"status": "success", "session": session})

@app.route("/api/mock/evaluate", methods=["POST"])
def evaluate_mock():
    data = request.json or {}
    company = data.get("company", "Microsoft")
    question = data.get("question", "")
    answer = data.get("answer", "")
    evaluation = mock_interviewer.evaluate_response(company, question, answer)
    return jsonify({"status": "success", "evaluation": evaluation})

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    print(f"🚀 Rukie Server running at http://127.0.0.1:{port}")
    app.run(host="0.0.0.0", port=port, debug=False)
