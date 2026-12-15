import os
import unittest
import json
from app import app
from core.db.database import init_db
from core.db.models import NetworkNodeDAO, NetworkEdgeDAO, ProfessorDAO
from core.ai.network_matcher import NetworkMatcher
from core.ai.roadmap_agent import RoadmapAgent
from core.ai.problem_triage import ProblemTriageEngine

class TestNetworkEnhancement(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        init_db()

    def setUp(self):
        self.client = app.test_client()

    def test_scenario1_professor_matching_google(self):
        """Scenario 1: Connect to professor & project tailored to Google systems/networks."""
        student_profile = {
            "full_name": "Kiran Kumar",
            "department": "Computer Science and Engineering",
            "current_semester": 3,
            "cgpa": 8.8,
            "dream_role": "SDE",
            "target_companies": ["Google"]
        }
        res = NetworkMatcher.match_professor_for_project(student_profile, target_company="Google")
        self.assertIsNotNone(res)
        self.assertIn("matched_professor", res)
        self.assertIn("matched_project", res)
        self.assertEqual(res["target_company"], "Google")
        self.assertIn("Tahiliani", res["matched_professor"]["name"])
        self.assertIn("Google", res["matched_project"]["target_companies"])
        self.assertTrue(len(res["pitch_template"]) > 100)
        self.assertIn("Google", res["pitch_template"])
        self.assertIn("Kiran Kumar", res["pitch_template"])

    def test_scenario1_professor_matching_amazon(self):
        """Scenario 1: Connect to professor & project tailored to Amazon distributed systems."""
        student_profile = {
            "full_name": "Rohan Gupta",
            "department": "Computer Science and Engineering",
            "current_semester": 4,
            "cgpa": 8.5,
            "dream_role": "Backend Engineer",
            "target_companies": ["Amazon"]
        }
        res = NetworkMatcher.match_professor_for_project(student_profile, target_company="Amazon")
        self.assertIsNotNone(res)
        self.assertIn("Chandavarkar", res["matched_professor"]["name"])
        self.assertIn("Raft", res["matched_project"]["title"])
        self.assertIn("Amazon", res["matched_project"]["target_companies"])
        self.assertIn("Rohan Gupta", res["pitch_template"])

    def test_scenario2_senior_matching_for_dynamic_programming(self):
        """Scenario 2: Student has problem with Dynamic Programming -> connect to DP masters."""
        seniors = NetworkMatcher.match_seniors_for_skill("mod_5", target_company="Google", limit=2)
        self.assertTrue(len(seniors) >= 1)
        # Sneha Rao cleared Google with verified DP mastery
        names = [s["name"] for s in seniors]
        self.assertIn("Sneha Rao", names)
        sneha = next(s for s in seniors if s["name"] == "Sneha Rao")
        self.assertEqual(sneha["company"], "Google")
        self.assertIn("Google offer", sneha["relevance_reason"])

    def test_scenario2_senior_matching_for_low_level_design(self):
        """Scenario 2: Student stuck with LLD / Design Patterns -> connect to Pooja Hegde (Amazon)."""
        seniors = NetworkMatcher.match_seniors_for_skill("mod_9", target_company="Amazon", limit=2)
        self.assertTrue(len(seniors) >= 1)
        names = [s["name"] for s in seniors]
        self.assertIn("Pooja Hegde", names)
        pooja = next(s for s in seniors if s["name"] == "Pooja Hegde")
        self.assertEqual(pooja["company"], "Amazon")

    def test_scenario2_copilot_triage_detects_skill(self):
        """Scenario 2: Problem triage detects skill and routes to expert mentor with rationale."""
        res = ProblemTriageEngine.process_student_query(
            student_id=1,
            query="I am struggling with Dynamic Programming state transitions and knapsack memoization.",
            student_profile={"target_companies": ["Google"], "department": "CSE"}
        )
        self.assertEqual(res["escalation_step"], 4)
        self.assertEqual(res["detected_skill_id"], "mod_5")
        self.assertIn("Sneha Rao", res["matched_mentor"]["name"])
        self.assertIn("Google", res["matched_mentor"]["company"])

    def test_knowledge_graph_edges(self):
        """Verify network_edges table has seeded relationships connecting all entities."""
        edges = NetworkEdgeDAO.get_all(limit=100)
        self.assertTrue(len(edges) >= 30)

        rel_types = {e["relationship_type"] for e in edges}
        self.assertIn("senior_placed_at", rel_types)
        self.assertIn("senior_expert_in", rel_types)
        self.assertIn("project_relevant_for", rel_types)
        self.assertIn("professor_researches", rel_types)
        self.assertIn("researched_under", rel_types)

        # Check professor edges for Dr. Tahiliani
        tahiliani_edges = NetworkEdgeDAO.get_edges_for_node("prof-nitk-01")
        self.assertTrue(len(tahiliani_edges) >= 2)

    def test_company_aware_roadmap_per_milestone_seniors(self):
        """Verify roadmap contains company intelligence, per-milestone seniors, and prof recommendation."""
        profile = {
            "user_id": 1,
            "dream_role": "SDE",
            "target_companies": ["Microsoft"],
            "current_semester": 3,
            "department": "Computer Science and Engineering",
            "weekly_hours": {"Monday": 3.0, "Tuesday": 3.0, "Wednesday": 3.0, "Thursday": 3.0, "Friday": 3.0}
        }
        roadmap = RoadmapAgent.generate_roadmap(profile)
        self.assertIn("company_intelligence", roadmap)
        self.assertEqual(roadmap["company_intelligence"]["company"], "Microsoft")
        self.assertIn("focus_areas", roadmap["company_intelligence"])
        self.assertIn("faculty_project_recommendation", roadmap)

        # Verify each milestone has relevant_seniors list
        for m in roadmap["milestones"]:
            self.assertIn("relevant_seniors", m)
            self.assertTrue(len(m["relevant_seniors"]) >= 1)

        # Verify capstone project milestone has recommended_professor
        project_milestones = [m for m in roadmap["milestones"] if "recommended_professor" in m]
        self.assertTrue(len(project_milestones) >= 1)
        rec = project_milestones[0]["recommended_professor"]
        self.assertIn("matched_professor", rec)
        self.assertIn("matched_project", rec)

    def test_api_professors_and_matching(self):
        """Test API endpoints for professors, project matching, and pitch generation."""
        # 1. GET /api/network/professors
        r = self.client.get("/api/network/professors")
        self.assertEqual(r.status_code, 200)
        profs = r.json["professors"]
        self.assertTrue(len(profs) >= 8)

        # 2. Filter by company
        r = self.client.get("/api/network/professors?company=Google")
        self.assertEqual(r.status_code, 200)
        google_profs = r.json["professors"]
        self.assertTrue(len(google_profs) >= 1)

        # 3. Match professor
        r = self.client.get("/api/network/match-professor?company=Microsoft")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json["target_company"], "Microsoft")
        self.assertIn("matched_professor", r.json)

        # 4. Match seniors for skill
        r = self.client.get("/api/network/match-seniors-for-skill?skill_id=mod_4&company=Google")
        self.assertEqual(r.status_code, 200)
        self.assertTrue(len(r.json["seniors"]) >= 1)

        # 5. Graph edges
        r = self.client.get("/api/network/edges")
        self.assertEqual(r.status_code, 200)
        self.assertTrue(len(r.json["edges"]) >= 30)

        # 6. Pitch generator
        pitch_payload = {
            "professor_id": "prof-nitk-01",
            "project_id": "proj-ebpf-01",
            "target_company": "Google"
        }
        r = self.client.post("/api/network/pitch-professor", json=pitch_payload)
        self.assertEqual(r.status_code, 200)
        self.assertIn("pitch_template", r.json)
        self.assertIn("Subject:", r.json["pitch_template"])

if __name__ == "__main__":
    unittest.main()
