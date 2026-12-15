import os
import json
import unittest
import tempfile

from app import app
from core.db.database import init_db, connect_db
from core.db.models import UserDAO, StudentProfileDAO, ResumeDAO, SkillDAO
from core.auth.service import register_user, login_user, verify_token
from core.ai.onboarding_agent import OnboardingAgent
from core.ai.resume_parser import ResumeParser

class Phase1TestSuite(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Use an isolated temporary database for test suite
        cls.test_db_fd, cls.test_db_path = tempfile.mkstemp(suffix=".db")
        os.environ["DATABASE_PATH"] = cls.test_db_path
        app.config["TESTING"] = True
        cls.client = app.test_client()

        # Initialize schema and seed data in test db
        with app.app_context():
            init_db()

    @classmethod
    def tearDownClass(cls):
        os.close(cls.test_db_fd)
        if os.path.exists(cls.test_db_path):
            try:
                os.remove(cls.test_db_path)
            except Exception:
                pass

    def test_01_db_schema_and_seeds(self):
        """Verify all tables exist and initial skills/network nodes are seeded."""
        conn = connect_db()
        cursor = conn.cursor()
        
        # Verify required tables
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = [r[0] for r in cursor.fetchall()]
        expected_tables = [
            "users", "student_profiles", "resumes", "skills",
            "roadmaps", "roadmap_milestones", "evidence_submissions",
            "career_index_history", "network_nodes", "network_edges", "help_requests"
        ]
        for t in expected_tables:
            self.assertIn(t, tables, f"Expected table '{t}' was not created.")

        # Verify seeded skills
        cursor.execute("SELECT COUNT(*) FROM skills")
        skill_count = cursor.fetchone()[0]
        self.assertGreaterEqual(skill_count, 10, "Skills should be seeded from roadmaps.")

        # Verify seeded authentic senior mentors
        cursor.execute("SELECT COUNT(*) FROM network_nodes WHERE is_mentor = 1")
        senior_count = cursor.fetchone()[0]
        self.assertEqual(senior_count, 23, "23 verified seniors should be seeded as mentors.")
        conn.close()

    def test_02_user_registration_and_validation(self):
        """Test registration validation rules and successful account creation."""
        # 1. Invalid email
        res = self.client.post("/api/auth/register", json={
            "email": "invalid-email",
            "password": "password123",
            "full_name": "Test User"
        })
        self.assertEqual(res.status_code, 400)
        self.assertIn("Invalid email", res.get_json()["message"])

        # 2. Short password
        res = self.client.post("/api/auth/register", json={
            "email": "student@nitk.edu",
            "password": "123",
            "full_name": "Test User"
        })
        self.assertEqual(res.status_code, 400)
        self.assertIn("at least 6 characters", res.get_json()["message"])

        # 3. Successful registration
        res = self.client.post("/api/auth/register", json={
            "email": "aditi.sharma@nitk.edu",
            "password": "securePassword2026!",
            "full_name": "Aditi Sharma",
            "role": "student"
        })
        self.assertEqual(res.status_code, 201)
        data = res.get_json()
        self.assertEqual(data["status"], "success")
        self.assertIn("token", data)
        self.assertEqual(data["user"]["email"], "aditi.sharma@nitk.edu")
        self.assertIsNotNone(data["profile"])

        # 4. Duplicate registration prevention
        res_dup = self.client.post("/api/auth/register", json={
            "email": "aditi.sharma@nitk.edu",
            "password": "anotherPassword!",
            "full_name": "Aditi Duplicate"
        })
        self.assertEqual(res_dup.status_code, 400)
        self.assertIn("already exists", res_dup.get_json()["message"])

    def test_03_user_login_and_me_endpoint(self):
        """Test login authentication, JWT verification, and /api/auth/me."""
        # 1. Incorrect password
        res_fail = self.client.post("/api/auth/login", json={
            "email": "aditi.sharma@nitk.edu",
            "password": "wrongPassword"
        })
        self.assertEqual(res_fail.status_code, 401)

        # 2. Correct password
        res_ok = self.client.post("/api/auth/login", json={
            "email": "aditi.sharma@nitk.edu",
            "password": "securePassword2026!"
        })
        self.assertEqual(res_ok.status_code, 200)
        data = res_ok.get_json()
        token = data["token"]
        self.assertTrue(bool(token))

        # 3. Access /api/auth/me without token -> 401
        res_unauth = self.client.get("/api/auth/me")
        self.assertEqual(res_unauth.status_code, 401)

        # 4. Access /api/auth/me with valid Bearer token -> 200
        headers = {"Authorization": f"Bearer {token}"}
        res_me = self.client.get("/api/auth/me", headers=headers)
        self.assertEqual(res_me.status_code, 200)
        me_data = res_me.get_json()
        self.assertEqual(me_data["user"]["email"], "aditi.sharma@nitk.edu")
        self.assertEqual(me_data["profile"]["college"], "NIT Surathkal")

    def test_04_conversational_onboarding_multiturn(self):
        """Test multi-turn natural onboarding conversation progression."""
        # Register a new student for fresh onboarding test
        reg_res = self.client.post("/api/auth/register", json={
            "email": "rohit.verma@nitk.edu",
            "password": "rohitPassword123",
            "full_name": "Rohit Verma",
            "role": "student"
        })
        token = reg_res.get_json()["token"]
        headers = {"Authorization": f"Bearer {token}"}

        # Turn 1: Initial greeting and academic background
        t1 = self.client.post("/api/onboarding/chat", json={
            "message": "Hi Rukie, I am Rohit from NIT Surathkal, 3rd year CSE with a CGPA of 8.6."
        }, headers=headers)
        self.assertEqual(t1.status_code, 200)
        d1 = t1.get_json()
        self.assertEqual(d1["current_stage"], "TECHNICAL_SKILLS")
        self.assertEqual(d1["extracted_data"]["college"], "NIT Surathkal")
        self.assertEqual(d1["extracted_data"]["current_year"], 3)
        self.assertEqual(d1["extracted_data"]["cgpa"], 8.6)
        self.assertFalse(d1["is_complete"])

        # Turn 2: Technical skills
        t2 = self.client.post("/api/onboarding/chat", json={
            "message": "I primarily code in C++ for DSA. I also know Python and built basic web apps in React and Node.js with SQL."
        }, headers=headers)
        self.assertEqual(t2.status_code, 200)
        d2 = t2.get_json()
        self.assertEqual(d2["current_stage"], "CAREER_AMBITIONS")
        self.assertIn("C++", d2["extracted_data"]["skills"])
        self.assertIn("React", d2["extracted_data"]["skills"])
        self.assertIn("SQL", d2["extracted_data"]["skills"])

        # Turn 3: Career ambitions
        t3 = self.client.post("/api/onboarding/chat", json={
            "message": "My dream role is SDE-1. I want to get placed at Microsoft or Google in next summer's campus placement drive."
        }, headers=headers)
        self.assertEqual(t3.status_code, 200)
        d3 = t3.get_json()
        self.assertEqual(d3["current_stage"], "INTERESTS_AND_PREFERENCES")
        self.assertEqual(d3["extracted_data"]["dream_role"], "SDE")
        self.assertIn("Microsoft", d3["extracted_data"]["target_companies"])

        # Turn 4: Interests and preferences
        t4 = self.client.post("/api/onboarding/chat", json={
            "message": "I love solving challenging algorithmic problems and systems design, but dislike frontend CSS styling."
        }, headers=headers)
        self.assertEqual(t4.status_code, 200)
        d4 = t4.get_json()
        self.assertEqual(d4["current_stage"], "PRACTICAL_CONSTRAINTS")

        # Turn 5: Practical constraints
        t5 = self.client.post("/api/onboarding/chat", json={
            "message": "I can comfortably give 3 hours daily on weekdays and 5 hours on weekends. I also have semester exams coming up next month."
        }, headers=headers)
        self.assertEqual(t5.status_code, 200)
        d5 = t5.get_json()
        self.assertEqual(d5["current_stage"], "COMPLETED")
        self.assertTrue(d5["is_complete"])
        self.assertIn("Onboarding Complete", d5["reply"])

        # Verify that student_profiles in DB was updated to 'completed'
        prof_res = self.client.get("/api/student/profile", headers=headers)
        prof_data = prof_res.get_json()["profile"]
        self.assertEqual(prof_data["onboarding_state"], "completed")
        self.assertEqual(prof_data["cgpa"], 8.6)
        self.assertEqual(prof_data["dream_role"], "SDE")

    def test_05_resume_parsing_and_claim_auditor(self):
        """Test resume entity extraction, skill detection, and claim auditor flags."""
        sample_resume_text = """
        Rohit Verma
        Email: rohit.verma@nitk.edu | Phone: +91 9876543210
        Education:
        B.Tech in Computer Science and Engineering, National Institute of Technology Karnataka (NITK) Surathkal
        CGPA: 8.65 / 10.0 (Graduation: 2026)

        Technical Skills:
        Languages: C++, Python, JavaScript, SQL
        Frameworks & Tools: React, Node.js, Express, Git, Docker
        Core: Data Structures & Algorithms, Object-Oriented Programming, Operating Systems, DBMS

        Claims & Achievements:
        - Solved 350+ LeetCode problems across Graphs and Dynamic Programming
        - Architected large-scale distributed microservices handling 100k requests/min
        - Built deep learning neural network for medical image segmentation

        Projects:
        - Distributed Key-Value Store: Built in C++ using Raft consensus protocol. GitHub: https://github.com/rohit/raft-kv
        - AlgoViz: Interactive algorithm visualizer deployed on web. Live: https://algoviz-demo.vercel.app
        """

        res = self.client.post("/api/onboarding/upload-resume", json={
            "text": sample_resume_text,
            "filename": "rohit_resume.txt"
        })
        self.assertEqual(res.status_code, 200)
        data = res.get_json()

        # Check extracted education
        self.assertEqual(data["education"]["college"], "NIT Surathkal")
        self.assertEqual(data["education"]["cgpa"], 8.65)
        self.assertEqual(data["education"]["degree"], "B.Tech")

        # Check extracted skills
        self.assertIn("C++", data["skills"])
        self.assertIn("Data Structures & Algorithms", data["skills"])
        self.assertIn("React", data["skills"])
        self.assertIn("Docker", data["skills"])

        # Check extracted evidence links
        self.assertIn("https://github.com/rohit/raft-kv", data["evidence_links"]["github"])
        self.assertIn("https://algoviz-demo.vercel.app", data["evidence_links"]["deployed"])

        # Check Claim Auditor
        flags = data["audit_flags"]
        self.assertTrue(len(flags) > 0, "Claim auditor should detect unverified claims.")
        
        # LeetCode 350+ claim without profile link should be flagged
        flag_types = [f["type"] for f in flags]
        self.assertIn("unverified_claim", flag_types)
        lc_flags = [f for f in flags if "LeetCode" in f.get("claim", "") or "Competitive" in f.get("claim", "")]
        self.assertTrue(len(lc_flags) > 0, "Unlinked 350+ LeetCode claim should be flagged for verification.")

    def test_06_profile_crud_persistence(self):
        """Test GET and PUT updates to student profile via DB."""
        # Register user
        reg = self.client.post("/api/auth/register", json={
            "email": "priya.nair@nitk.edu",
            "password": "priyaPassword123",
            "full_name": "Priya Nair"
        })
        token = reg.get_json()["token"]
        headers = {"Authorization": f"Bearer {token}"}

        # Update profile via PUT
        put_res = self.client.put("/api/student/profile", json={
            "dream_role": "Backend Engineer",
            "target_companies": ["Amazon", "Uber", "Oracle"],
            "current_year": 3,
            "cgpa": 9.1
        }, headers=headers)
        self.assertEqual(put_res.status_code, 200)

        # Retrieve profile via GET and verify persistence
        get_res = self.client.get("/api/student/profile", headers=headers)
        prof = get_res.get_json()["profile"]
        self.assertEqual(prof["dream_role"], "Backend Engineer")
        self.assertIn("Amazon", prof["target_companies"])
        self.assertEqual(prof["cgpa"], 9.1)

    def test_07_backward_compatibility_existing_endpoints(self):
        """Ensure all pre-existing platform routes continue functioning seamlessly."""
        # 1. Reality Check
        rc_res = self.client.get("/api/reality-check")
        self.assertEqual(rc_res.status_code, 200)
        self.assertIn("reality_check", rc_res.get_json())

        # 2. Roadmaps
        rm_res = self.client.get("/api/roadmaps")
        self.assertEqual(rm_res.status_code, 200)
        self.assertIn("roadmaps", rm_res.get_json())

        # 3. Skills
        sk_res = self.client.get("/api/skills")
        self.assertEqual(sk_res.status_code, 200)
        self.assertIn("skills", sk_res.get_json())

        # 4. Senior Journeys
        sj_res = self.client.get("/api/senior-journeys")
        self.assertEqual(sj_res.status_code, 200)
        self.assertEqual(len(sj_res.get_json()["journeys"]), 23)

        # 5. Career Index
        ci_res = self.client.get("/api/career-index")
        self.assertEqual(ci_res.status_code, 200)
        self.assertIn("career_index", ci_res.get_json())

if __name__ == "__main__":
    unittest.main()

