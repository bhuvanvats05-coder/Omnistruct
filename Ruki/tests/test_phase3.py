import os
import json
import unittest
import tempfile

from app import app
from core.db.database import init_db, connect_db
from core.db.models import UserDAO, StudentProfileDAO, RoadmapDAO, RoadmapMilestoneDAO, EvidenceDAO, CareerIndexDAO
from core.ai.skill_card_generator import SkillCardGenerator
from core.evidence.service import EvidenceService

class Phase3TestSuite(unittest.TestCase):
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

    def test_01_skill_card_generation(self):
        """Verify SkillCardGenerator builds a complete actionable interactive card."""
        profile = {
            "id": 1,
            "dream_role": "SDE",
            "weekly_hours": {"Monday": 3.0, "Tuesday": 3.0, "Wednesday": 3.0},
            "verified_skills": ["C++", "DSA"]
        }
        res = SkillCardGenerator.get_next_skill_card(student_id=1, student_profile=profile)
        self.assertIn("mentor_intro", res)
        card = res["skill_card"]
        self.assertEqual(card["type"], "interactive_skill_card")
        self.assertIn("skill_name", card)
        self.assertIn("action", card)
        self.assertEqual(card["action"]["label"], "Start Learning")
        self.assertTrue(card["action"]["opens_workspace"])
        self.assertTrue(len(card["weekly_study_schedule"]) >= 3)
        self.assertIn("+", card["career_index_contribution"])

    def test_02_in_chat_skill_card_recommendation(self):
        """Test /api/ask responds with interactive skill card when asked for next skill."""
        res = self.client.post("/api/ask", json={
            "query": "What skill should I learn next?"
        })
        self.assertEqual(res.status_code, 200)
        data = res.get_json()["result"]
        self.assertEqual(data["type"], "skill_card_recommendation")
        self.assertIn("skill_card", data)
        self.assertEqual(data["skill_card"]["action"]["label"], "Start Learning")

    def test_03_skill_workspace_api(self):
        """Test GET /api/skills/<skill_id>/workspace returns 4-week structure and resources."""
        res = self.client.get("/api/skills/mod_2/workspace")
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertEqual(data["status"], "success")
        self.assertIn("skill", data)
        self.assertEqual(data["skill"]["id"], "mod_2")
        self.assertTrue(len(data["weekly_structure"]) >= 4)
        self.assertTrue(len(data["recommended_resources"]) > 0)

    def test_04_evidence_submission_and_tier_assignment(self):
        """Test evidence submission with GitHub URL assigns artifact_verified and updates CareerIndex."""
        # 1. Register student
        reg = self.client.post("/api/auth/register", json={
            "email": "manish.kumar@nitk.edu",
            "password": "manishPass2026!",
            "full_name": "Manish Kumar"
        })
        token = reg.get_json()["token"]
        headers = {"Authorization": f"Bearer {token}"}

        # 2. Generate roadmap first
        rm_res = self.client.post("/api/roadmap/generate", headers=headers)
        self.assertEqual(rm_res.status_code, 200)
        milestone = rm_res.get_json()["roadmap"]["milestones"][0]
        m_id = milestone["id"]
        skill_id = milestone["skill_id"]

        # 3. Submit GitHub proof for this milestone
        sub_res = self.client.post(f"/api/skills/{skill_id}/submit-evidence", json={
            "title": "Two Pointers & Sliding Window Solutions Repo",
            "artifact_type": "github_repo",
            "evidence_url": "https://github.com/manish/two-pointers-solutions",
            "milestone_id": m_id
        }, headers=headers)
        self.assertEqual(sub_res.status_code, 200)
        sub_data = sub_res.get_json()

        # Assert verification tier assignment
        submission = sub_data["submission"]
        self.assertEqual(submission["verification_tier"], "artifact_verified")
        self.assertEqual(sub_data["updated_milestone"]["status"], "completed")

        # Assert CareerIndex recalculation
        ci = sub_data["career_index"]
        self.assertGreater(ci["career_index_score"], 0)
        self.assertIn("proof_of_work", ci["breakdown"])

    def test_05_career_index_history_tracking(self):
        """Test GET /api/career-index/history returns recorded score snapshots."""
        res = self.client.get("/api/career-index/history")
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertEqual(data["status"], "success")
        history = data["history"]
        self.assertTrue(len(history) >= 1)
        snapshot = history[0]
        self.assertIn("score", snapshot)
        self.assertIn("tier", snapshot)
        self.assertIn("factors_breakdown", snapshot)

if __name__ == "__main__":
    unittest.main()

