import unittest
from app import app
from core.ai.network_matcher import NetworkMatcher
from core.ai.problem_triage import ProblemTriageEngine
from core.db.models import NetworkNodeDAO, HelpRequestDAO

class TestPhase5NetworkAndEscalation(unittest.TestCase):
    """
    Unit test suite for Phase 5: Multi-Role Student-Professor Network & 6-Step Escalation System.
    """

    def setUp(self):
        self.client = app.test_client()

    def test_network_matcher_explainable(self):
        profile = {
            "name": "Bhanu",
            "department": "Computer Science and Engineering",
            "current_semester": 5,
            "dream_role": "SDE",
            "target_companies": ["Microsoft"]
        }
        res = NetworkMatcher.match_mentor(profile, query="How do I crack the Microsoft SDE onsite loop?")
        matched = res["matched_mentor"]
        self.assertIsNotNone(matched)
        self.assertIn("Microsoft", matched["company"])
        self.assertIn("Recommended because", res["match_rationale"])
        self.assertIn("Microsoft", res["match_rationale"])

        # Zero fabrication check: node must exist in database
        node_in_db = NetworkNodeDAO.get_by_id(matched["id"])
        self.assertIsNotNone(node_in_db)
        self.assertEqual(node_in_db["name"], matched["name"])

    def test_consent_gated_request_formulation(self):
        profile = {
            "name": "Aditi Sharma",
            "department": "Information Technology",
            "current_semester": 6,
            "dream_role": "Cloud SDE"
        }
        mentor = {
            "id": "sr-nitk-01",
            "name": "Arjun M.",
            "company": "Microsoft"
        }
        formulation = NetworkMatcher.formulate_help_request(
            student_profile=profile,
            mentor_info=mentor,
            problem_summary="Stuck on distributed cache consistency and Raft consensus",
            attempts_log="- Read MIT 6.824 notes\n- Attempted basic leader election"
        )
        self.assertTrue(formulation["consent_required"])
        self.assertEqual(formulation["status"], "pending_student_consent")
        self.assertIn("Hi Arjun M.", formulation["formulated_request"])
        self.assertIn("distributed cache", formulation["formulated_request"])

    def test_6_step_escalation_lifecycle(self):
        # 1. Tier 1 Small Blocker should resolve at Step 2 (Direct Automated Solution)
        t1_res = ProblemTriageEngine.process_student_query(
            student_id=1,
            query="Git push rejected non-fast-forward error"
        )
        self.assertEqual(t1_res["escalation_step"], 2)
        self.assertEqual(t1_res["resolution_type"], "direct_automated_solution")

        # 2. Subjective / Honest Silence query triggers Step 4 with Consent Gating
        subjective_query = "Should I pick Microsoft Core Cloud team or AWS Database team for internship return offer?"
        t3_res = ProblemTriageEngine.process_student_query(
            student_id=1,
            query=subjective_query
        )
        self.assertEqual(t3_res["escalation_step"], 4)
        self.assertEqual(t3_res["resolution_type"], "honest_silence_escalation")
        self.assertTrue(t3_res["consent_required"])
        self.assertIn("honest_silence_message", t3_res)

        req = t3_res["help_request"]
        req_id = req["id"]
        self.assertEqual(req["status"], "pending_consent")

        # 3. Step 5: Student grants consent
        c_res = ProblemTriageEngine.grant_consent_and_dispatch(req_id)
        self.assertEqual(c_res["escalation_step"], 5)
        self.assertEqual(c_res["status"], "dispatched_to_mentor")

        # 4. Step 6: Mentor submits advice and 1:1 contact link
        m_res = ProblemTriageEngine.mentor_submit_advice(
            request_id=req_id,
            advice_text="At Microsoft Cloud, you work closer with Azure core infra. Take it if you enjoy distributed systems.",
            direct_connect_url="https://teams.microsoft.com/l/chat"
        )
        self.assertEqual(m_res["escalation_step"], 6)
        self.assertEqual(m_res["status"], "resolved")
        self.assertIn("distributed systems", m_res["request"]["mentor_response"])

    def test_api_endpoints_phase5(self):
        # 1. GET /api/network/nodes
        r_nodes = self.client.get("/api/network/nodes")
        self.assertEqual(r_nodes.status_code, 200)
        d_nodes = r_nodes.get_json()
        self.assertTrue(d_nodes["count"] >= 20)

        # 2. GET /api/network/match
        r_match = self.client.get("/api/network/match?company=Google")
        self.assertEqual(r_match.status_code, 200)
        d_match = r_match.get_json()
        self.assertIn("Google", d_match["matched_mentor"]["company"])

        # 3. POST /api/escalation/triage
        r_triage = self.client.post("/api/escalation/triage", json={
            "query": "Should I accept PPO or sit for upcoming Google drive?"
        })
        self.assertEqual(r_triage.status_code, 200)
        d_triage = r_triage.get_json()
        self.assertEqual(d_triage["escalation_step"], 4)
        req_id = d_triage["help_request"]["id"]

        # 4. POST /api/escalation/consent/:id
        r_consent = self.client.post(f"/api/escalation/consent/{req_id}")
        self.assertEqual(r_consent.status_code, 200)
        self.assertEqual(r_consent.get_json()["status"], "dispatched_to_mentor")

        # 5. GET /api/mentor/requests
        r_mentor = self.client.get("/api/mentor/requests")
        self.assertEqual(r_mentor.status_code, 200)
        self.assertTrue(len(r_mentor.get_json()["requests"]) >= 1)

        # 6. POST /api/mentor/requests/:id/respond
        r_respond = self.client.post(f"/api/mentor/requests/{req_id}/respond", json={
            "advice": "Evaluate compensation and personal learning trajectory before giving up PPO.",
            "direct_connect_url": "https://linkedin.com/in/mentor"
        })
        self.assertEqual(r_respond.status_code, 200)
        self.assertEqual(r_respond.get_json()["status"], "resolved")

        # 7. GET /api/admin/network-overview
        r_admin = self.client.get("/api/admin/network-overview")
        self.assertEqual(r_admin.status_code, 200)
        ov = r_admin.get_json()["overview"]
        self.assertTrue(ov["total_network_nodes"] >= 20)
        self.assertTrue(ov["resolved_requests"] >= 1)

if __name__ == "__main__":
    unittest.main()

