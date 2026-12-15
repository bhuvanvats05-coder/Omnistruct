import sys
import os

# Add root directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from core.classifier import QueryClassifier
from core.strategic_advisor import StrategicAdvisor
from core.adaptive_planner import AdaptiveWeeklyPlanner
from core.career_index import CareerIndexEngine
from core.reality_check import RealityCheckEngine
from core.mock_interviewer import MockInterviewer

def test_classifier():
    c1 = QueryClassifier.classify("API returns CORS error when React calls Express")
    assert c1["tier"] == 1
    assert c1["category"] == "small_blocker"

    c2 = QueryClassifier.classify("How did seniors crack Microsoft SDE at NITK?")
    assert c2["tier"] == 2
    assert c2["category"] == "strategic_decision"

def test_strategic_advisor_blocker():
    advisor = StrategicAdvisor()
    res = advisor.answer_query("API returns CORS error")
    assert res["tier"] == 1
    assert "Express" in res["title"] or "CORS" in res["title"]
    assert "solution_markdown" in res

def test_strategic_advisor_ground_truth():
    advisor = StrategicAdvisor()
    res = advisor.answer_query("How to crack Microsoft SDE at NITK?")
    assert res["tier"] == 2
    if res["type"] == "strategic_verified_answer":
        assert len(res["citations"]) > 0
        assert any("Microsoft" in c.get("company", "") for c in res["citations"])

def test_honest_silence_escalation():
    advisor = StrategicAdvisor()
    # Query with no match in the verified DB
    res = advisor.answer_query("Should I do research in quantum computing or fullstack for obscure startups?")
    assert res["tier"] == 2
    assert res["type"] == "strategic_escalation"
    assert "senior_connect_card" in res
    assert res["action"] == "connect_with_senior"

def test_adaptive_planner_and_self_healing():
    planner = AdaptiveWeeklyPlanner(weekly_hours={
        "Monday": 2.0, "Tuesday": 2.0, "Wednesday": 2.0,
        "Thursday": 2.0, "Friday": 2.0, "Saturday": 4.0, "Sunday": 4.0
    })
    dummy_roadmap = {
        "phases": [{
            "modules": [{
                "id": "mod_test",
                "name": "Trees Test",
                "hours": 10,
                "tasks": ["Task 1", "Task 2"]
            }]
        }]
    }
    sched = planner.generate_schedule(dummy_roadmap)
    assert len(sched["daily_schedule"]) == 7
    assert sched["next_todo"] is not None

    # Test Self-Healing
    healed = planner.self_heal_plan(sched, missed_task_ids=["mod_test_t0"])
    assert healed["status"] == "self_healed"
    assert "daily_schedule" in healed

def test_career_index():
    sample_student = {
        "artifacts": [
            {"title": "Repo", "type": "deployed_project", "verification_tier": "artifact_verified"},
            {"title": "Offer", "type": "internship_offer", "verification_tier": "network_verified"}
        ],
        "verified_skills": ["C++", "DSA", "OOP", "DBMS"],
        "completed_task_ids": ["t1", "t2", "t3"],
        "total_roadmap_tasks": 20,
        "weekly_active_days": 5,
        "active_weeks_streak": 3
    }
    ci = CareerIndexEngine.calculate_index(sample_student)
    assert ci["career_index_score"] > 0
    assert ci["max_score"] == 1000
    assert "proof_of_work" in ci["breakdown"]
    assert "skill_coverage" in ci["breakdown"]

def test_reality_check():
    engine = RealityCheckEngine()
    analysis = engine.analyze_student_standing({
        "semester": 3,
        "branch": "CSE",
        "leetcode_solved": 70,
        "projects_count": 1,
        "dream_role": "SDE"
    })
    assert analysis["current_stage"] == "Semester 3"
    assert "comparison" in analysis
    assert len(analysis["action_items"]) > 0

def test_mock_interviewer():
    mock = MockInterviewer()
    session = mock.start_interview_session("Microsoft")
    assert session["company"] == "Microsoft"
    assert "question" in session

    eval_result = mock.evaluate_response(
        "Microsoft",
        session["question"],
        "I will use BFS level order traversal with a queue. Time complexity is O(N) and space complexity is O(N). For edge cases, if root is null, return empty."
    )
    assert eval_result["score"] >= 70
    assert eval_result["passed"] is True

if __name__ == "__main__":
    test_classifier()
    test_strategic_advisor_blocker()
    test_strategic_advisor_ground_truth()
    test_honest_silence_escalation()
    test_adaptive_planner_and_self_healing()
    test_career_index()
    test_reality_check()
    test_mock_interviewer()
    print("✅ ALL 7 RUKIE ENGINE TESTS PASSED PERFECTLY!")
