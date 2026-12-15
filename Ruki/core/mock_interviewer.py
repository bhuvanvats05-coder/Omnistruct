import json
import os
import random
from typing import Dict, Any, List

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")

class MockInterviewer:
    """
    Rukie's Company-Specific Mock Interview Engine for NIT Surathkal.
    Simulates real on-campus interview rounds for Microsoft, Amazon, Oracle, and Google,
    utilizing questions and grading rubrics directly reported by seniors who cleared them.
    """

    def __init__(self):
        interviews_path = os.path.join(DATA_DIR, "nitk_company_interviews.json")
        with open(interviews_path, "r", encoding="utf-8") as f:
            self.interviews = json.load(f)

    def _reload(self):
        interviews_path = os.path.join(DATA_DIR, "nitk_company_interviews.json")
        with open(interviews_path, "r", encoding="utf-8") as f:
            self.interviews = json.load(f)

    def get_supported_companies(self) -> List[Dict[str, str]]:
        self._reload()
        valid = [item for item in self.interviews if len(item.get("actual_questions", [])) > 0]
        return [{"company": item["company"], "role": item.get("role", "SDE"), "question_count": len(item.get("actual_questions", []))} for item in valid]

    def start_interview_session(self, company_name: str) -> Dict[str, Any]:
        self._reload()
        match = next((item for item in self.interviews if item["company"].lower() == company_name.lower()), None)
        if not match:
            match = self.interviews[0] # default to Microsoft

        questions = match.get("actual_questions", [])
        selected_q = questions[0] if questions else {
            "round": "Technical 1",
            "question": "Implement an inverted index in C++ or Java.",
            "difficulty": "Medium",
            "senior_tip": "Focus on memory trade-offs."
        }

        return {
            "session_id": f"mock-{match['company'].lower()}-{random.randint(1000, 9999)}",
            "company": match["company"],
            "role": match["role"],
            "interviewer_persona": f"{match['company']} Senior Technical Interviewer",
            "round": selected_q.get("round", "Technical Round 1"),
            "question": selected_q["question"],
            "difficulty": selected_q.get("difficulty", "Medium"),
            "senior_pro_tip": selected_q.get("senior_tip", "Clarify edge cases first."),
            "evaluation_rubric": [
                "Time & Space Complexity analysis",
                "Clean naming & OOP modularity",
                "Handling of null, boundary, and overflow edge cases",
                "Communication of trade-offs before writing code"
            ]
        }

    def evaluate_response(self, company_name: str, question: str, user_answer: str) -> Dict[str, Any]:
        """
        Evaluates the student's solution against the senior rubric.
        """
        ans_lower = user_answer.strip().lower()
        word_count = len(user_answer.split())

        # Rubric heuristics based on real technical interviews
        complexity_mentioned = any(kw in ans_lower for kw in ["o(n)", "o(log n)", "o(1)", "complexity", "time complexity", "space complexity"])
        edge_cases_mentioned = any(kw in ans_lower for kw in ["null", "empty", "corner case", "edge case", "overflow", "boundary", "negative"])
        data_structure_mentioned = any(kw in ans_lower for kw in ["queue", "stack", "hashmap", "hash", "tree", "bfs", "dfs", "heap", "pointer", "array", "mutex"])

        score = 50 # baseline
        positives = []
        gaps = []

        if word_count > 40:
            score += 15
            positives.append("Detailed walkthrough and architectural explanation provided.")
        else:
            gaps.append("Answer is somewhat brief; remember to think out loud and explain intermediate steps.")

        if complexity_mentioned:
            score += 15
            positives.append("Explicitly discussed Big-O time and space complexity.")
        else:
            gaps.append("Did not state the worst-case Time and Space complexity upfront.")

        if edge_cases_mentioned:
            score += 15
            positives.append("Identified critical edge cases (e.g., null pointers, empty collections, or boundary values).")
        else:
            gaps.append("Missing explicit handling for corner cases (e.g., empty tree, duplicate values, overflow).")

        if data_structure_mentioned:
            score += 5
            positives.append("Selected appropriate data structures matching the company's expectation.")

        final_score = min(100, score)

        return {
            "score": final_score,
            "passed": final_score >= 70,
            "status": "Cleared the bar" if final_score >= 70 else "Needs Refinement",
            "positives": positives,
            "identified_gaps": gaps,
            "senior_verdict": (
                f"Good effort! At {company_name} on-campus drives, interviewers evaluate whether you communicate "
                f"before coding. {'You demonstrated solid fundamentals.' if final_score >= 70 else 'Refine your edge case communication to guarantee an offer.'}"
            )
        }

