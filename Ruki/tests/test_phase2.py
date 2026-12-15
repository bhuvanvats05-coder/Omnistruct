import os
import json
import unittest
import tempfile

from app import app
from core.db.database import init_db, connect_db
from core.db.models import UserDAO, StudentProfileDAO, RoadmapDAO, RoadmapMilestoneDAO
from core.auth.service import register_user
from core.ai.skill_gap_engine import SkillGapEngine
from core.ai.roadmap_agent import RoadmapAgent

class Phase2TestSuite(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.test_db_fd, cls.test_db_path = tempfile.mkstemp(suffix=".db")
        os.environ["DATABASE_PATH"] = cls.test_db_path
        app.config["TESTING"] = True
        cls.client = app.test_client()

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

    def test_01_skill_gap_diagnostic(self):
        """Test skill gap engine accurately identifies missing critical vs mastered skills."""
        # Student with basic C++ and Git
        profile = {
            "current_semester": 3,
            "dream_role": "SDE",
            "leetcode_solved": 45,
            "verified_skills": ["C++", "Git"],
            "interests": ["DSA"]
        }
        diag = SkillGapEngine.diagnose_gaps(profile)
        self.assertEqual(diag["current_semester"], 3)
        self.assertIn("Software Development Engineer", diag["target_role"])

        missing_names = [s["name"] for s in diag["missing_critical"]]
        # Trees, DP, OS, DBMS should be flagged as missing critical
        self.assertTrue(any("Trees" in n for n in missing_names))
        self.assertTrue(any("Operating Systems" in n for n in missing_names))
        self.assertTrue(any("DBMS" in n for n in missing_names))

        # LeetCode assessment should detect gap
        lc_diag = diag["leetcode_assessment"]
        self.assertEqual(lc_diag["current_solved"], 45)
        self.assertGreater(lc_diag["benchmark_for_sem"], 100)
        self.assertEqual(lc_diag["standing"], "Behind Senior Benchmark")

    def test_02_roadmap_prerequisite_ordering(self):
        """Verify topological sort orders prerequisite foundations before advanced topics."""
        profile = {
            "current_semester": 3,
            "dream_role": "SDE",
            "target_companies": ["Microsoft"],
            "weekly_hours": {"Monday": 3.0, "Tuesday": 3.0, "Wednesday": 3.0, "Thursday": 3.0, "Friday": 3.0, "Saturday": 5.0, "Sunday": 5.0},
            "verified_skills": [],
            "interests": []
        }
        roadmap = RoadmapAgent.generate_roadmap(profile)
        milestones = roadmap["milestones"]
        self.assertTrue(len(milestones) > 0)

        # Check sequence order
        skill_order = [m["skill_id"] for m in milestones]
        
        # If mod_1 (C++ STL) and mod_2 (Linear DS) are in roadmap, mod_1 must precede mod_2
        if "mod_1" in skill_order and "mod_2" in skill_order:
            self.assertLess(skill_order.index("mod_1"), skill_order.index("mod_2"))

        # Linear DS (mod_2) must precede Trees (mod_3)
        if "mod_2" in skill_order and "mod_3" in skill_order:
            self.assertLess(skill_order.index("mod_2"), skill_order.index("mod_3"))

        # Trees (mod_3) must precede Graphs (mod_4)
        if "mod_3" in skill_order and "mod_4" in skill_order:
            self.assertLess(skill_order.index("mod_3"), skill_order.index("mod_4"))

    def test_03_explainable_senior_benchmark_citations(self):
        """Verify roadmap milestones cite authentic senior benchmarks from real dataset."""
        profile = {
            "current_semester": 4,
            "dream_role": "SDE",
            "target_companies": ["Microsoft"],
            "weekly_hours": {"Monday": 3.0, "Tuesday": 3.0},
            "verified_skills": ["C++", "DSA"]
        }
        roadmap = RoadmapAgent.generate_roadmap(profile)
        senior = roadmap["senior_benchmark"]
        self.assertIn("Arjun", senior["name"])
        self.assertEqual(senior["placed_company"], "Microsoft")
        self.assertEqual(senior["batch"], 2024)

        # Check that milestone explanations mention authentic recruiter & senior details
        explanations = [m["why_recommended"] for m in roadmap["milestones"]]
        self.assertTrue(any("Microsoft" in exp for exp in explanations))

    def test_04_roadmap_api_endpoints(self):
        """Test /api/roadmap/diagnostic, /api/roadmap/generate, /api/roadmap/current, /api/roadmap/recalibrate."""
        # 1. Register authenticated user
        reg_res = self.client.post("/api/auth/register", json={
            "email": "kavya.rao@nitk.edu",
            "password": "kavyaPassword2026!",
            "full_name": "Kavya Rao"
        })
        self.assertEqual(reg_res.status_code, 201)
        token = reg_res.get_json()["token"]
        headers = {"Authorization": f"Bearer {token}"}

        # 2. Test diagnostic endpoint
        diag_res = self.client.get("/api/roadmap/diagnostic", headers=headers)
        self.assertEqual(diag_res.status_code, 200)
        self.assertIn("diagnostic", diag_res.get_json())

        # 3. Test generate endpoint
        gen_res = self.client.post("/api/roadmap/generate", headers=headers)
        self.assertEqual(gen_res.status_code, 200)
        rm_data = gen_res.get_json()["roadmap"]
        self.assertIn("id", rm_data)
        self.assertEqual(rm_data["status"], "active")
        self.assertTrue(len(rm_data["milestones"]) > 0)
        roadmap_id = rm_data["id"]

        # 4. Test current endpoint
        cur_res = self.client.get("/api/roadmap/current", headers=headers)
        self.assertEqual(cur_res.status_code, 200)
        cur_data = cur_res.get_json()["roadmap"]
        self.assertEqual(cur_data["id"], roadmap_id)
        self.assertEqual(len(cur_data["milestones"]), len(rm_data["milestones"]))

        # 5. Test milestone progress update
        first_m = rm_data["milestones"][0]
        m_id = first_m["id"]
        put_m = self.client.put(f"/api/roadmap/milestone/{m_id}", json={
            "current_progress_pct": 100,
            "status": "completed"
        }, headers=headers)
        self.assertEqual(put_m.status_code, 200)
        updated_m = put_m.get_json()["milestone"]
        self.assertEqual(updated_m["current_progress_pct"], 100)
        self.assertEqual(updated_m["status"], "completed")

        # 6. Test recalibrate endpoint
        recal_res = self.client.put("/api/roadmap/recalibrate", headers=headers)
        self.assertEqual(recal_res.status_code, 200)
        recal_data = recal_res.get_json()["roadmap"]
        self.assertEqual(recal_data["status"], "active")

    def test_05_database_persistence_verification(self):
        """Verify roadmaps and milestones are properly stored and queryable in SQLite."""
        conn = connect_db()
        cursor = conn.cursor()
        cursor.execute("SELECT count(*) FROM roadmaps")
        rm_count = cursor.fetchone()[0]
        self.assertGreaterEqual(rm_count, 1)

        cursor.execute("SELECT count(*) FROM roadmap_milestones")
        ms_count = cursor.fetchone()[0]
        self.assertGreaterEqual(ms_count, 1)
        conn.close()

if __name__ == "__main__":
    unittest.main()

