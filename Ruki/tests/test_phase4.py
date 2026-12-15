import unittest
from app import app
from core.ai.learning_assistant import SkillAwareAssistant

class TestPhase4LearningAssistant(unittest.TestCase):
    """
    Unit test suite for Phase 4: Skill-Aware Learning Assistant & Level-Adapted Pedagogy.
    """

    def setUp(self):
        self.client = app.test_client()

    def test_concept_explanation_level_adaptation(self):
        # 1. Foundation student
        foundation_profile = {
            "skills": ["C++"],
            "academic_background": {"cgpa": 7.0},
            "verified_skills": []
        }
        res_foundation = SkillAwareAssistant.answer_query(
            student_id=1,
            skill_id="mod_2",
            query="Explain how two-pointer convergence works intuitively",
            student_profile=foundation_profile
        )
        self.assertEqual(res_foundation["intent"], "concept_explanation")
        self.assertEqual(res_foundation["pedagogical_level"], "foundation")
        self.assertIn("State Invariant", res_foundation["explanation"])
        self.assertIn("twoSumSorted", res_foundation["code_example"])
        self.assertTrue(len(res_foundation["key_takeaways"]) >= 2)

        # 2. Advanced student (verified skill)
        adv_profile = {
            "skills": ["C++", "Python", "DSA", "DBMS", "OS"],
            "academic_background": {"cgpa": 9.2},
            "verified_skills": ["mod_2"]
        }
        res_adv = SkillAwareAssistant.answer_query(
            student_id=1,
            skill_id="mod_2",
            query="Explain two-pointer convergence and memory tradeoffs",
            student_profile=adv_profile
        )
        self.assertEqual(res_adv["pedagogical_level"], "advanced")
        self.assertIn("cache locality", res_adv["explanation"].lower())

    def test_code_snippet_debugging(self):
        buggy_code = """
        int binarySearch(vector<int>& arr, int target) {
            int low = 0, high = arr.size() - 1;
            while (low <= high) {
                int mid = (low + high) / 2;
                if (arr[mid] == target) return mid;
                else if (arr[mid] < target) low = mid + 1;
                else high = mid - 1;
            }
            return -1;
        }
        """
        res = SkillAwareAssistant.answer_query(
            student_id=1,
            skill_id="mod_2",
            query="Why might this fail on very large arrays?",
            code_snippet=buggy_code
        )
        self.assertEqual(res["intent"], "debug_code")
        self.assertIn("Integer Overflow", res["explanation"])
        self.assertEqual(res["primary_language"], "C++")

    def test_interview_deep_dive(self):
        res = SkillAwareAssistant.answer_query(
            student_id=1,
            skill_id="mod_2",
            query="How does Google or Microsoft test this in interview rounds?"
        )
        self.assertEqual(res["intent"], "interview_deep_dive")
        self.assertIn("Google", res["explanation"])
        self.assertTrue(len(res["key_takeaways"]) >= 2)

    def test_practice_challenge(self):
        res = SkillAwareAssistant.answer_query(
            student_id=1,
            skill_id="mod_2",
            query="Give me a practice challenge for this week",
            current_week=3
        )
        self.assertEqual(res["intent"], "practice_challenge")
        self.assertIn("Week 3", res["title"])
        self.assertTrue(len(res["grounded_resources"]) >= 1)

    def test_api_endpoint_ask_assistant(self):
        payload = {
            "query": "Explain LRU cache eviction and doubly linked list pointers",
            "current_week": 2
        }
        response = self.client.post("/api/skills/mod_2/ask-assistant", json=payload)
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertEqual(data["status"], "success")
        tutor = data["tutor_response"]
        self.assertIn("explanation", tutor)
        self.assertIn("code_example", tutor)
        self.assertEqual(tutor["skill_id"], "mod_2")

if __name__ == "__main__":
    unittest.main()

