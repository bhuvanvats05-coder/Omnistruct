import unittest
import json
import time
from app import app
from core.db.database import init_db

class TestFullPlatformLifecycle(unittest.TestCase):
    """
    Phase 6: End-to-End Platform Integration & Verification Suite.
    Validates the complete 10-stage student and mentor career development journey.
    """

    @classmethod
    def setUpClass(cls):
        init_db()

    def setUp(self):
        self.client = app.test_client()

    def test_complete_platform_journey(self):
        # -------------------------------------------------------------
        # STAGE 1: Authentication & User Registration
        # -------------------------------------------------------------
        unique_email = f"e2e_student_{int(time.time() * 1000)}@nitk.edu"
        reg_payload = {
            "email": unique_email,
            "password": "strongPassword123",
            "full_name": "Rohan Deshmukh",
            "role": "student"
        }
        r_reg = self.client.post("/api/auth/register", json=reg_payload)
        self.assertEqual(r_reg.status_code, 201)
        auth_data = r_reg.get_json()
        self.assertEqual(auth_data["status"], "success")
        token = auth_data["token"]
        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }

        # -------------------------------------------------------------
        # STAGE 2: Multi-Turn Conversational Onboarding
        # -------------------------------------------------------------
        # Turn 1: Academic Background
        r_ob1 = self.client.post("/api/onboarding/chat", headers=headers, json={
            "message": "I am in 4th semester, CSE branch at NITK with 8.8 CGPA"
        })
        self.assertEqual(r_ob1.status_code, 200)
        self.assertEqual(r_ob1.get_json()["current_stage"], "TECHNICAL_SKILLS")

        # Turn 2: Technical Skills
        r_ob2 = self.client.post("/api/onboarding/chat", headers=headers, json={
            "message": "I know C++, Python, and have solved 250 LeetCode problems on Trees and Graphs"
        })
        self.assertEqual(r_ob2.status_code, 200)
        self.assertEqual(r_ob2.get_json()["current_stage"], "CAREER_AMBITIONS")

        # Turn 3: Career Ambitions
        r_ob3 = self.client.post("/api/onboarding/chat", headers=headers, json={
            "message": "My dream role is SDE at Microsoft or Google"
        })
        self.assertEqual(r_ob3.status_code, 200)

        # Verify structured profile exists
        r_prof = self.client.get("/api/student/profile", headers=headers)
        self.assertEqual(r_prof.status_code, 200)
        prof = r_prof.get_json()["profile"]
        self.assertEqual(prof["dream_role"], "SDE")
        self.assertEqual(prof["department"], "Computer Science and Engineering")

        # -------------------------------------------------------------
        # STAGE 3: Skill Gap Diagnostic & Personalized Roadmap Generation
        # -------------------------------------------------------------
        r_diag = self.client.get("/api/roadmap/diagnostic", headers=headers)
        self.assertEqual(r_diag.status_code, 200)
        diag = r_diag.get_json()["diagnostic"]
        self.assertIn("missing_critical", diag)

        r_rm = self.client.post("/api/roadmap/generate", headers=headers)
        self.assertEqual(r_rm.status_code, 200)
        rm_data = r_rm.get_json()["roadmap"]
        self.assertTrue(len(rm_data["milestones"]) > 0)
        first_ms = rm_data["milestones"][0]
        skill_id = first_ms.get("skill_id", "mod_2")
        milestone_id = first_ms["id"]

        # -------------------------------------------------------------
        # STAGE 4: In-Chat Next Skill Recommendation Card
        # -------------------------------------------------------------
        r_ask = self.client.post("/api/ask", headers=headers, json={
            "query": "What skill should I learn next?"
        })
        self.assertEqual(r_ask.status_code, 200)
        ask_data = r_ask.get_json()["result"]
        self.assertEqual(ask_data["type"], "skill_card_recommendation")
        card = ask_data["skill_card"]
        self.assertTrue(card["action"]["opens_workspace"])

        # -------------------------------------------------------------
        # STAGE 5: Dedicated Skill Workspace & Syllabus
        # -------------------------------------------------------------
        r_ws = self.client.get(f"/api/skills/{skill_id}/workspace", headers=headers)
        self.assertEqual(r_ws.status_code, 200)
        ws_data = r_ws.get_json()
        self.assertEqual(ws_data["status"], "success")
        self.assertTrue(len(ws_data["weekly_structure"]) >= 1)

        # -------------------------------------------------------------
        # STAGE 6: Skill-Aware Embedded AI Learning Tutor
        # -------------------------------------------------------------
        r_tutor = self.client.post(f"/api/skills/{skill_id}/ask-assistant", headers=headers, json={
            "query": "Explain how two-pointer convergence avoids O(N^2) quadratic checks",
            "current_week": 1
        })
        self.assertEqual(r_tutor.status_code, 200)
        tutor_data = r_tutor.get_json()["tutor_response"]
        self.assertIn("explanation", tutor_data)
        self.assertIn("code_example", tutor_data)

        # -------------------------------------------------------------
        # STAGE 7: Proof-of-Work Evidence Vault & CareerIndex Recalculation
        # -------------------------------------------------------------
        r_ev = self.client.post(f"/api/skills/{skill_id}/submit-evidence", headers=headers, json={
            "title": "Optimized Two-Pointer Subarray Engine",
            "artifact_type": "github_repo",
            "evidence_url": "https://github.com/rohan/two-pointer-engine",
            "milestone_id": milestone_id
        })
        self.assertEqual(r_ev.status_code, 200)
        ev_data = r_ev.get_json()
        self.assertEqual(ev_data["submission"]["verification_tier"], "artifact_verified")
        self.assertTrue(ev_data["career_index"]["career_index_score"] > 0)

        # Check CareerIndex audit history
        r_ci_hist = self.client.get("/api/career-index/history", headers=headers)
        self.assertEqual(r_ci_hist.status_code, 200)
        self.assertTrue(len(r_ci_hist.get_json()["history"]) >= 1)

        # -------------------------------------------------------------
        # STAGE 8: 6-Step Escalation with Honest Silence & Consent Gating
        # -------------------------------------------------------------
        r_esc = self.client.post("/api/escalation/triage", headers=headers, json={
            "query": "Should I accept PPO from current company or sit for upcoming Microsoft drive?"
        })
        self.assertEqual(r_esc.status_code, 200)
        esc_data = r_esc.get_json()
        self.assertEqual(esc_data["escalation_step"], 4)
        self.assertTrue(esc_data["consent_required"])
        self.assertIn("Recommended because", esc_data["match_rationale"])
        req_id = esc_data["help_request"]["id"]

        # Student grants explicit consent (Step 5)
        r_consent = self.client.post(f"/api/escalation/consent/{req_id}", headers=headers)
        self.assertEqual(r_consent.status_code, 200)
        self.assertEqual(r_consent.get_json()["status"], "dispatched_to_mentor")

        # -------------------------------------------------------------
        # STAGE 9: Senior Mentor Review & Advice Dispatch (Step 6)
        # -------------------------------------------------------------
        r_mentor_list = self.client.get("/api/mentor/requests", headers=headers)
        self.assertEqual(r_mentor_list.status_code, 200)
        self.assertTrue(len(r_mentor_list.get_json()["requests"]) >= 1)

        r_respond = self.client.post(f"/api/mentor/requests/{req_id}/respond", headers=headers, json={
            "advice": "Compare engineering depth and team culture before deciding. Reach out if you want a mock interview.",
            "direct_connect_url": "https://teams.microsoft.com/l/chat"
        })
        self.assertEqual(r_respond.status_code, 200)
        self.assertEqual(r_respond.get_json()["status"], "resolved")

        # -------------------------------------------------------------
        # STAGE 10: Admin Network Analytics Overview
        # -------------------------------------------------------------
        r_admin = self.client.get("/api/admin/network-overview", headers=headers)
        self.assertEqual(r_admin.status_code, 200)
        admin_data = r_admin.get_json()["overview"]
        self.assertTrue(admin_data["total_network_nodes"] >= 20)
        self.assertTrue(admin_data["resolved_requests"] >= 1)

if __name__ == "__main__":
    unittest.main()
