import os
import sqlite3
import json
from contextlib import contextmanager
from flask import g

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DEFAULT_DB_PATH = os.path.join(BASE_DIR, "data", "rukie.db")

def get_db_path():
    return os.environ.get("DATABASE_PATH", DEFAULT_DB_PATH)

def connect_db():
    db_path = get_db_path()
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn

def get_db():
    """Get database connection for current Flask request context or standalone."""
    try:
        if "db" not in g:
            g.db = connect_db()
        return g.db
    except RuntimeError:
        # Outside Flask application context
        return connect_db()

def close_db(e=None):
    """Close db connection attached to Flask context."""
    db = g.pop("db", None) if "db" in g else None
    if db is not None:
        db.close()

@contextmanager
def db_transaction():
    """Context manager for explicit database transactions."""
    conn = connect_db()
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

def init_db():
    """Create all required tables according to DATA_DICTIONARY.md and seed initial skills."""
    conn = connect_db()
    cursor = conn.cursor()

    # 1. users
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        email TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        full_name TEXT NOT NULL,
        role TEXT NOT NULL DEFAULT 'student',
        is_active BOOLEAN DEFAULT 1,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        last_login DATETIME NULL
    );
    """)

    # 2. student_profiles
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS student_profiles (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER UNIQUE NOT NULL,
        college TEXT NOT NULL DEFAULT 'NIT Surathkal',
        department TEXT NOT NULL DEFAULT 'Computer Science and Engineering',
        current_year INTEGER NOT NULL DEFAULT 2,
        current_semester INTEGER NOT NULL DEFAULT 3,
        cgpa REAL NULL,
        dream_role TEXT NOT NULL DEFAULT 'SDE',
        target_companies TEXT NULL,
        interests TEXT NULL,
        dislikes TEXT NULL,
        constraints_json TEXT NULL,
        weekly_hours TEXT NULL,
        onboarding_state TEXT NOT NULL DEFAULT 'unstarted',
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
    );
    """)

    # 3. resumes
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS resumes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id INTEGER NOT NULL,
        filename TEXT NOT NULL,
        original_name TEXT NOT NULL,
        file_path TEXT NOT NULL,
        file_size INTEGER NOT NULL,
        mime_type TEXT NOT NULL,
        extracted_text TEXT NULL,
        parsed_skills TEXT NULL,
        parsed_projects TEXT NULL,
        parsed_experience TEXT NULL,
        audit_flags TEXT NULL,
        uploaded_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (student_id) REFERENCES users (id) ON DELETE CASCADE
    );
    """)

    # 4. skills
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS skills (
        id TEXT PRIMARY KEY,
        name TEXT NOT NULL,
        category TEXT NOT NULL,
        description TEXT NOT NULL,
        why_it_matters TEXT NOT NULL,
        prerequisites TEXT NULL,
        estimated_hours INTEGER NOT NULL DEFAULT 30,
        standard_syllabus TEXT NULL
    );
    """)

    # 5. roadmaps
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS roadmaps (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id INTEGER NOT NULL,
        title TEXT NOT NULL,
        target_role TEXT NOT NULL,
        total_hours REAL NOT NULL,
        status TEXT NOT NULL DEFAULT 'active',
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (student_id) REFERENCES users (id) ON DELETE CASCADE
    );
    """)

    # 6. roadmap_milestones
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS roadmap_milestones (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        roadmap_id INTEGER NOT NULL,
        skill_id TEXT NOT NULL,
        sequence_order INTEGER NOT NULL,
        phase_name TEXT NOT NULL,
        weekly_breakdown_json TEXT NULL,
        status TEXT NOT NULL DEFAULT 'not_started',
        current_progress_pct INTEGER DEFAULT 0,
        completed_at DATETIME NULL,
        FOREIGN KEY (roadmap_id) REFERENCES roadmaps (id) ON DELETE CASCADE,
        FOREIGN KEY (skill_id) REFERENCES skills (id)
    );
    """)

    # 7. evidence_submissions
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS evidence_submissions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id INTEGER NOT NULL,
        milestone_id INTEGER NULL,
        skill_id TEXT NOT NULL,
        title TEXT NOT NULL,
        artifact_type TEXT NOT NULL,
        evidence_url TEXT NULL,
        verification_tier TEXT NOT NULL DEFAULT 'unverified',
        reviewer_feedback TEXT NULL,
        verified_at DATETIME NULL,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (student_id) REFERENCES users (id) ON DELETE CASCADE,
        FOREIGN KEY (milestone_id) REFERENCES roadmap_milestones (id) ON DELETE SET NULL,
        FOREIGN KEY (skill_id) REFERENCES skills (id)
    );
    """)

    # 8. career_index_history
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS career_index_history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id INTEGER NOT NULL,
        score REAL NOT NULL,
        tier TEXT NOT NULL,
        percentile_college REAL NULL,
        factors_breakdown_json TEXT NULL,
        calculated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (student_id) REFERENCES users (id) ON DELETE CASCADE
    );
    """)

    # 9. network_nodes
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS network_nodes (
        id TEXT PRIMARY KEY,
        name TEXT NOT NULL,
        role TEXT NOT NULL,
        department TEXT NOT NULL,
        batch_year INTEGER NULL,
        company TEXT NULL,
        placement_package_lpa REAL NULL,
        expertise_skills TEXT NULL,
        bio TEXT NULL,
        is_mentor BOOLEAN DEFAULT 0,
        contact_preference TEXT DEFAULT 'in_app'
    );
    """)

    # 10. network_edges
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS network_edges (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        source_node_id TEXT NOT NULL,
        target_node_id TEXT NOT NULL,
        relationship_type TEXT NOT NULL,
        strength REAL DEFAULT 1.0,
        description TEXT NULL,
        FOREIGN KEY (source_node_id) REFERENCES network_nodes (id) ON DELETE CASCADE,
        FOREIGN KEY (target_node_id) REFERENCES network_nodes (id) ON DELETE CASCADE
    );
    """)

    # 11. help_requests
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS help_requests (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id INTEGER NOT NULL,
        skill_id TEXT NOT NULL,
        milestone_id INTEGER NULL,
        escalation_step INTEGER NOT NULL DEFAULT 1,
        summary TEXT NOT NULL,
        attempts_log TEXT NULL,
        matched_mentor_id TEXT NULL,
        match_rationale TEXT NULL,
        formulated_request TEXT NULL,
        student_consent INTEGER NOT NULL DEFAULT 0,
        mentor_response TEXT NULL,
        direct_connect_url TEXT NULL,
        status TEXT NOT NULL DEFAULT 'pending',
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (student_id) REFERENCES users (id) ON DELETE CASCADE,
        FOREIGN KEY (skill_id) REFERENCES skills (id),
        FOREIGN KEY (matched_mentor_id) REFERENCES network_nodes (id)
    );
    """)

    conn.commit()

    # Migrate columns if existing table lacked them
    migrate_help_requests_schema(conn)

    # Seed master skills if empty
    seed_skills_if_empty(conn)
    # Seed network nodes from verified seniors dataset if empty
    seed_network_from_seniors_if_empty(conn)
    # Seed professors and knowledge graph edges if empty
    seed_professors_and_graph_if_empty(conn)
    # Seed demo user for unauthenticated backward compatibility
    seed_demo_user_if_empty(conn)

    conn.close()

def seed_demo_user_if_empty(conn):
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM users WHERE id = 1")
    count = cursor.fetchone()[0]
    if count == 0:
        cursor.execute("""
            INSERT OR IGNORE INTO users (id, email, password_hash, full_name, role)
            VALUES (1, 'bhanu@nitk.edu', 'pbkdf2:sha256:default_demo_hash', 'Bhanu', 'student')
        """)
        cursor.execute("""
            INSERT OR IGNORE INTO student_profiles (
                user_id, college, department, current_year, current_semester, cgpa,
                dream_role, target_companies, interests, dislikes, constraints_json,
                weekly_hours, onboarding_state
            ) VALUES (
                1, 'NIT Surathkal', 'Computer Science and Engineering', 2, 3, 8.5,
                'SDE', '["Microsoft", "Amazon", "Google"]', '["C++", "DSA", "OOP"]', '[]',
                '{"exam_period": false, "daily_max_hours": 4}',
                '{"Monday": 2.5, "Tuesday": 2.0, "Wednesday": 2.5, "Thursday": 2.0, "Friday": 3.0, "Saturday": 4.0, "Sunday": 4.0}',
                'completed'
            )
        """)
        conn.commit()

def seed_skills_if_empty(conn):
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM skills")
    count = cursor.fetchone()[0]
    if count > 0:
        return

    # Seed from data/sde_roadmaps.json
    roadmaps_path = os.path.join(BASE_DIR, "data", "sde_roadmaps.json")
    if os.path.exists(roadmaps_path):
        with open(roadmaps_path, "r", encoding="utf-8") as f:
            roadmaps = json.load(f)

        for rm in roadmaps:
            for phase in rm.get("phases", []):
                for mod in phase.get("modules", []):
                    mod_id = mod.get("id")
                    name = mod.get("name")
                    hours = mod.get("hours", 30)
                    tasks = mod.get("tasks", [])
                    proof = mod.get("required_proof", "Practical implementation")
                    category = "DSA" if "DSA" in phase.get("name", "") or "Data Structures" in phase.get("name", "") else \
                               "Core CS" if "Core CS" in phase.get("name", "") or "OS" in name or "DBMS" in name else \
                               "System Design" if "Design" in name else "Dev"

                    syllabus = [
                        {"week": 1, "topic": f"Foundations of {name}", "tasks": tasks[:1] if tasks else ["Read fundamentals", "Setup environment"]},
                        {"week": 2, "topic": f"Core Practice in {name}", "tasks": tasks[1:2] if len(tasks) > 1 else ["Solve 15 targeted problems"]},
                        {"week": 3, "topic": f"Advanced Problem Solving & Edge Cases", "tasks": ["Timed mock challenges", "Benchmark optimizations"]},
                        {"week": 4, "topic": f"Proof-of-Work & Evaluation", "tasks": [f"Submit proof: {proof}"]}
                    ]

                    cursor.execute("""
                    INSERT OR IGNORE INTO skills (id, name, category, description, why_it_matters, prerequisites, estimated_hours, standard_syllabus)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """, (
                        mod_id,
                        name,
                        category,
                        f"Mastery of {name} as specified in {rm.get('title')}",
                        f"Critical competency tested in Tier-1 technical screenings and campus placements. Required proof: {proof}",
                        json.dumps([]),
                        hours,
                        json.dumps(syllabus)
                    ))
        conn.commit()

def seed_network_from_seniors_if_empty(conn):
    """Populate authentic senior network nodes strictly from nitk_senior_journeys.json."""
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM network_nodes")
    count = cursor.fetchone()[0]
    if count > 0:
        return

    seniors_path = os.path.join(BASE_DIR, "data", "nitk_senior_journeys.json")
    if os.path.exists(seniors_path):
        with open(seniors_path, "r", encoding="utf-8") as f:
            seniors = json.load(f)

        for s in seniors:
            node_id = s.get("id", f"node-{len(s.get('name','senior'))}")
            name = s.get("name", "NITK Senior")
            dept = s.get("branch", "Computer Science and Engineering")
            batch = s.get("batch_year", 2024)
            comp = s.get("placed_company", "Tier 1 Tech")
            pkg = float(s.get("ctc_lpa", 25.0))
            skills = json.dumps(s.get("verified_skills", []))
            bio = s.get("quote", f"Placed at {comp}. Happy to guide juniors through campus placements.")

            cursor.execute("""
            INSERT OR IGNORE INTO network_nodes (id, name, role, department, batch_year, company, placement_package_lpa, expertise_skills, bio, is_mentor, contact_preference)
            VALUES (?, ?, 'mentor', ?, ?, ?, ?, ?, ?, 1, 'in_app')
            """, (node_id, name, dept, batch, comp, pkg, skills, bio))
        conn.commit()

def migrate_help_requests_schema(conn):
    """Safely adds missing columns to help_requests if created under an earlier schema."""
    cursor = conn.cursor()
    cursor.execute("PRAGMA table_info(help_requests)")
    existing_cols = {row[1] for row in cursor.fetchall()}

    columns_to_add = [
        ("match_rationale", "TEXT NULL"),
        ("formulated_request", "TEXT NULL"),
        ("student_consent", "INTEGER NOT NULL DEFAULT 0"),
        ("mentor_response", "TEXT NULL"),
        ("direct_connect_url", "TEXT NULL")
    ]

    for col_name, col_type in columns_to_add:
        if col_name not in existing_cols:
            cursor.execute(f"ALTER TABLE help_requests ADD COLUMN {col_name} {col_type}")
    conn.commit()


def seed_professors_and_graph_if_empty(conn):
    """
    Populate faculty network nodes, canonical company/skill entities, and
    grounded knowledge graph edges connecting seniors, professors, companies, and skills.
    """
    cursor = conn.cursor()

    # 1. Seed Company Entity Nodes (so foreign keys in network_edges are strictly valid)
    companies = [
        ("comp-microsoft", "Microsoft", "Tier-1 Tech", "Operating Systems, Concurrency, Trees, DBMS"),
        ("comp-google", "Google", "Tier-1 Tech", "Graph Algorithms, DP, High-Performance Systems"),
        ("comp-amazon", "Amazon", "Tier-1 Tech", "LLD, Leadership Principles, Microservices"),
        ("comp-oracle", "Oracle", "Tier-1 Tech", "DBMS Internals, SQL Optimization, Core OS"),
        ("comp-deshaw", "DE Shaw", "Tier-1 Quant", "Advanced DP, Concurrency, Bit Manipulation"),
        ("comp-sprinklr", "Sprinklr", "Tier-1 Tech", "Complex DP, Graph BFS/DFS, Real-time Streaming"),
        ("comp-uber", "Uber", "Tier-1 Tech", "Graph Algorithms, Low-Level Design, Microservices"),
        ("comp-goldman", "Goldman Sachs", "Tier-1 Fintech", "Data Structures, Financial Integrity, Core Java"),
        ("comp-cisco", "Cisco", "Tier-1 Tech", "Computer Networks, Linux Kernel, Network Security, Protocols"),
        ("comp-intel", "Intel", "Tier-1 Tech", "Computer Architecture, Memory Systems, Low-Level C++"),
        ("comp-qualcomm", "Qualcomm", "Tier-1 Tech", "Embedded Systems, Edge AI, Concurrency, Hardware")
    ]
    for cid, cname, cat, bio in companies:
        cursor.execute("""
            INSERT OR IGNORE INTO network_nodes (id, name, role, department, batch_year, company, placement_package_lpa, expertise_skills, bio, is_mentor, contact_preference)
            VALUES (?, ?, 'company', 'Industry', 2024, ?, 45.0, ?, ?, 0, 'careers')
        """, (cid, cname, cname, json.dumps(["SDE", "Cloud", "Systems"]), bio))

    # 2. Seed Skill Entity Nodes
    skills_list = [
        ("skill-mod_1", "C++ STL / Java Collections", "DSA", "Language syntax, iterators, containers"),
        ("skill-mod_2", "Linear Data Structures & Two Pointers", "DSA", "Arrays, two pointers, sliding window"),
        ("skill-mod_3", "Trees & Binary Search Trees", "DSA", "BST traversals, LCA, serialization"),
        ("skill-mod_4", "Graph Algorithms & BFS/DFS", "DSA", "Dijkstra, topological sort, bipartite graphs"),
        ("skill-mod_5", "Dynamic Programming Patterns", "DSA", "1D/2D DP, state compression, knapsack"),
        ("skill-mod_6", "Full-Stack Proof-of-Work Project", "Dev", "Full-stack apps, WebSockets, deployments"),
        ("skill-mod_7", "Operating Systems (OS)", "Core CS", "Virtual memory, paging, threads, synchronization"),
        ("skill-mod_8", "DBMS & SQL", "Core CS", "ACID, B+ Trees, indexing, complex joins"),
        ("skill-mod_9", "Low-Level Design (LLD)", "System Design", "SOLID principles, OOP design patterns"),
        ("skill-mod_10", "Company OA Sprints", "Placement", "Timed tests, edge cases, speed coding"),
        ("skill-mod_11", "Mock Interviews & Behavioral", "Placement", "STAR method, behavioral, culture fit")
    ]
    for sid, sname, cat, bio in skills_list:
        cursor.execute("""
            INSERT OR IGNORE INTO network_nodes (id, name, role, department, batch_year, company, placement_package_lpa, expertise_skills, bio, is_mentor, contact_preference)
            VALUES (?, ?, 'skill', ?, 2024, 'NIT Surathkal', 0.0, ?, ?, 0, 'curriculum')
        """, (sid, sname, cat, json.dumps([sname]), bio))

    # 3. Seed Professors from nitk_professors.json
    profs_path = os.path.join(BASE_DIR, "data", "nitk_professors.json")
    if os.path.exists(profs_path):
        with open(profs_path, "r", encoding="utf-8") as f:
            professors = json.load(f)

        for p in professors:
            pid = p["id"]
            pname = p["name"]
            pdept = p.get("department", "CSE")
            plab = p.get("lab_name", "Research Lab")
            skills = json.dumps(p.get("research_areas", []))
            bio = f"{p.get('designation', 'Professor')} directing {plab}. Office: {p.get('office', 'CSE')}. Email: {p.get('email')}."
            cursor.execute("""
                INSERT OR IGNORE INTO network_nodes (id, name, role, department, batch_year, company, placement_package_lpa, expertise_skills, bio, is_mentor, contact_preference)
                VALUES (?, ?, 'professor', ?, 2024, ?, 0.0, ?, ?, 0, ?)
            """, (pid, pname, pdept, plab, skills, bio, p.get("contact_preference", "email")))

    # 4. Seed Network Edges if empty
    cursor.execute("SELECT COUNT(*) FROM network_edges")
    edge_count = cursor.fetchone()[0]
    if edge_count == 0:
        # A. Senior -> Company Placement Edges
        senior_placements = [
            ("sr-nitk-01", "comp-microsoft", "senior_placed_at", 1.0, "Bagged Microsoft IDC SDE-1 offer at ₹51 LPA following summer internship"),
            ("sr-nitk-02", "comp-amazon", "senior_placed_at", 1.0, "Bagged Amazon SDE offer at ₹45 LPA via campus drive"),
            ("sr-nitk-03", "comp-oracle", "senior_placed_at", 1.0, "Joined Oracle Cloud Infrastructure (OCI) at ₹38 LPA"),
            ("sr-nitk-04", "comp-google", "senior_placed_at", 1.0, "Bagged Google SDE-1 offer at ₹55 LPA following 4 technical rounds")
        ]
        for src, tgt, rtype, strn, desc in senior_placements:
            cursor.execute("""
                INSERT INTO network_edges (source_node_id, target_node_id, relationship_type, strength, description)
                VALUES (?, ?, ?, ?, ?)
            """, (src, tgt, rtype, strn, desc))

        # B. Senior -> Skill Verified Expertise Edges
        senior_skills = [
            ("sr-nitk-01", "skill-mod_3", "senior_expert_in", 0.95, "Solved 40+ Tree & BST problems; tested in Microsoft Round 1"),
            ("sr-nitk-01", "skill-mod_7", "senior_expert_in", 0.98, "Mastered virtual memory & page replacement; grilled in Microsoft Round 2"),
            ("sr-nitk-01", "skill-mod_8", "senior_expert_in", 0.92, "Deep knowledge of ACID transactions & indexing; built CollabIDE"),
            ("sr-nitk-02", "skill-mod_9", "senior_expert_in", 0.98, "Excelled at Amazon LLD & Design Patterns (Factory, Strategy)"),
            ("sr-nitk-02", "skill-mod_6", "senior_expert_in", 0.95, "Built full-stack microservices deployed on AWS with Docker"),
            ("sr-nitk-03", "skill-mod_8", "senior_expert_in", 0.98, "Oracle DBMS specialist; B+ Trees and complex SQL queries"),
            ("sr-nitk-03", "skill-mod_1", "senior_expert_in", 0.92, "Java Collections & JVM memory tuning expert"),
            ("sr-nitk-04", "skill-mod_4", "senior_expert_in", 0.99, "Google graph master; solved 80+ hard graph problems on LeetCode/Codeforces"),
            ("sr-nitk-04", "skill-mod_5", "senior_expert_in", 0.98, "Dynamic programming champion; 2D state compression specialist")
        ]
        for src, tgt, rtype, strn, desc in senior_skills:
            cursor.execute("""
                INSERT INTO network_edges (source_node_id, target_node_id, relationship_type, strength, description)
                VALUES (?, ?, ?, ?, ?)
            """, (src, tgt, rtype, strn, desc))

        # C. Professor -> Company Project Relevance Edges
        prof_company_edges = [
            ("prof-nitk-01", "comp-google", "project_relevant_for", 0.96, "eBPF packet processing research directly prepares for Google Networking Systems interviews"),
            ("prof-nitk-01", "comp-microsoft", "project_relevant_for", 0.94, "Linux kernel telemetry maps to Microsoft Azure low-latency cloud infrastructure"),
            ("prof-nitk-02", "comp-amazon", "project_relevant_for", 0.97, "Raft consensus distributed key-value store directly maps to AWS DynamoDB / S3 teams"),
            ("prof-nitk-02", "comp-google", "project_relevant_for", 0.95, "Distributed systems fault tolerance aligns with Google Bigtable/Spanner infrastructure"),
            ("prof-nitk-03", "comp-microsoft", "project_relevant_for", 0.95, "Knowledge graphs and RAG pipelines directly align with Microsoft Copilot Applied AI"),
            ("prof-nitk-03", "comp-google", "project_relevant_for", 0.94, "NLP information extraction aligns with Google Search Ranking & Deep Learning"),
            ("prof-nitk-04", "comp-google", "project_relevant_for", 0.92, "Edge computer vision and TensorRT optimization aligns with Google Pixel / Android AI"),
            ("prof-nitk-04", "comp-uber", "project_relevant_for", 0.93, "Real-time video tracking maps to Uber autonomous perception and logistics"),
            ("prof-nitk-05", "comp-oracle", "project_relevant_for", 0.95, "GPU parallel analytics and Kafka event streaming maps to Oracle Cloud Big Data"),
            ("prof-nitk-05", "comp-deshaw", "project_relevant_for", 0.96, "High-performance CUDA graph computing prepares for DE Shaw quant infrastructure"),
            ("prof-nitk-06", "comp-cisco", "project_relevant_for", 0.95, "Zero-Trust microsegmentation & mTLS maps to Cisco and Microsoft cloud security"),
            ("prof-nitk-07", "comp-microsoft", "project_relevant_for", 0.98, "Lock-free concurrent memory allocator provides gold-standard proof for Microsoft OS interviews"),
            ("prof-nitk-07", "comp-oracle", "project_relevant_for", 0.96, "Hardware cache invalidation & atomic CAS maps to Oracle database storage engine"),
            ("prof-nitk-08", "comp-amazon", "project_relevant_for", 0.96, "Two-Tower deep learning recommender maps directly to Amazon Personalize & retail search"),
            ("prof-nitk-08", "comp-sprinklr", "project_relevant_for", 0.94, "Vector retrieval with HNSW maps to Sprinklr real-time social analytics")
        ]
        for src, tgt, rtype, strn, desc in prof_company_edges:
            cursor.execute("""
                INSERT OR IGNORE INTO network_edges (source_node_id, target_node_id, relationship_type, strength, description)
                VALUES (?, ?, ?, ?, ?)
            """, (src, tgt, rtype, strn, desc))

        # D. Professor -> Skill Research Domain Edges
        prof_skills = [
            ("prof-nitk-01", "skill-mod_7", "professor_researches", 0.98, "Directs Systems and Networking lab focusing on Linux kernel internals"),
            ("prof-nitk-02", "skill-mod_6", "professor_researches", 0.95, "Supervises production-grade distributed microservices projects"),
            ("prof-nitk-03", "skill-mod_6", "professor_researches", 0.94, "Supervises modern LLM and RAG full-stack projects"),
            ("prof-nitk-04", "skill-mod_6", "professor_researches", 0.92, "Supervises computer vision inference and Edge AI pipelines"),
            ("prof-nitk-05", "skill-mod_4", "professor_researches", 0.96, "Parallel graph algorithms on GPUs using CUDA"),
            ("prof-nitk-07", "skill-mod_7", "professor_researches", 0.99, "Directs Computer Architecture and OS Memory Subsystems lab"),
            ("prof-nitk-08", "skill-mod_4", "professor_researches", 0.92, "Graph neural networks and vector search ranking")
        ]
        for src, tgt, rtype, strn, desc in prof_skills:
            cursor.execute("""
                INSERT OR IGNORE INTO network_edges (source_node_id, target_node_id, relationship_type, strength, description)
                VALUES (?, ?, ?, ?, ?)
            """, (src, tgt, rtype, strn, desc))

        # E. Senior -> Professor Research Collaboration Edges
        senior_prof_edges = [
            ("sr-nitk-01", "prof-nitk-01", "researched_under", 1.0, "Collaborated on Linux network socket benchmarking under Dr. Tahiliani before Microsoft interviews"),
            ("sr-nitk-02", "prof-nitk-02", "researched_under", 1.0, "Built microservice consensus prototype under Dr. Chandavarkar before Amazon drive"),
            ("sr-nitk-04", "prof-nitk-03", "researched_under", 1.0, "Completed NLP text classification project under Dr. Sowmya Kamath before Google OA"),
            ("sr-nitk-03", "prof-nitk-07", "researched_under", 1.0, "Studied memory hierarchy and concurrency under Dr. Basavaraj Talawar")
        ]
        for src, tgt, rtype, strn, desc in senior_prof_edges:
            cursor.execute("""
                INSERT INTO network_edges (source_node_id, target_node_id, relationship_type, strength, description)
                VALUES (?, ?, ?, ?, ?)
            """, (src, tgt, rtype, strn, desc))

    conn.commit()


