import re
from typing import Dict, Any, List, Optional
from core.db.models import SkillDAO, StudentProfileDAO

class SkillAwareAssistant:
    """
    Skill-Aware AI Learning Assistant that provides level-adapted pedagogy,
    code snippet diagnosis, and curriculum-grounded guidance directly inside
    the student's active skill learning workspace.
    """

    @classmethod
    def answer_query(cls, student_id: int, skill_id: str, query: str,
                     code_snippet: str = "", current_week: int = 1,
                     student_profile: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Processes a learning inquiry or code debug request within the context of
        a specific skill and the student's unique background.
        """
        # 1. Fetch Skill & Profile Context
        skill = SkillDAO.get_by_id(skill_id)
        skill_name = skill["name"] if skill else skill_id.replace("mod_", "Module ").replace("_", " ").title()
        category = skill.get("category", "DSA") if skill else "DSA"
        
        profile = student_profile or StudentProfileDAO.get_by_user_id(student_id) or {}
        declared_skills = profile.get("skills", [])
        primary_lang = cls._detect_primary_language(declared_skills, code_snippet)
        dream_role = profile.get("dream_role", "SDE")
        
        # 2. Determine Pedagogical Level (Foundation, Intermediate, Advanced)
        pedagogical_level = cls._determine_level(skill_id, declared_skills, profile)
        
        # 3. Detect Student Intent
        query_clean = (query or "").strip().lower()
        has_code = bool(code_snippet and code_snippet.strip())
        
        if has_code or any(w in query_clean for w in ["debug", "error", "bug", "why is this failing", "tle", "segfault", "wrong answer", "fix"]):
            intent = "debug_code"
        elif any(w in query_clean for w in ["interview", "asked", "microsoft", "google", "amazon", "round", "oa", "tier-1"]):
            intent = "interview_deep_dive"
        elif any(w in query_clean for w in ["practice", "problem", "exercise", "question", "quiz", "challenge"]):
            intent = "practice_challenge"
        else:
            intent = "concept_explanation"

        # 4. Synthesize Level-Adapted Pedagogical Response
        if intent == "debug_code":
            response = cls._handle_debug(query, code_snippet, skill_name, primary_lang, pedagogical_level)
        elif intent == "interview_deep_dive":
            response = cls._handle_interview(query, skill_name, dream_role, primary_lang, pedagogical_level)
        elif intent == "practice_challenge":
            response = cls._handle_practice(query, skill_name, primary_lang, pedagogical_level, current_week)
        else:
            response = cls._handle_concept(query, skill_name, primary_lang, pedagogical_level)

        # 5. Attach Grounded Resources & Skill Alignment
        curated_refs = cls._get_relevant_resources(skill_name, category)
        response.update({
            "skill_id": skill_id,
            "skill_name": skill_name,
            "pedagogical_level": pedagogical_level,
            "primary_language": primary_lang,
            "intent": intent,
            "grounded_resources": curated_refs
        })

        return response

    @staticmethod
    def _detect_primary_language(declared_skills: List[str], code_snippet: str) -> str:
        snippet_lower = (code_snippet or "").lower()
        if "#include" in snippet_lower or "std::" in snippet_lower or "cout" in snippet_lower or "vector<" in snippet_lower:
            return "C++"
        if "def " in snippet_lower or "import " in snippet_lower or "self." in snippet_lower:
            return "Python"
        if "public class" in snippet_lower or "system.out" in snippet_lower or "arraylist<" in snippet_lower:
            return "Java"
        
        for s in declared_skills:
            sl = s.lower()
            if "c++" in sl or "cpp" in sl:
                return "C++"
            if "python" in sl:
                return "Python"
            if "java" in sl and "script" not in sl:
                return "Java"
        return "C++"

    @staticmethod
    def _determine_level(skill_id: str, declared_skills: List[str], profile: Dict[str, Any]) -> str:
        verified_skills = profile.get("verified_skills", [])
        if skill_id in verified_skills:
            return "advanced"
        
        skill_count = len(declared_skills)
        cgpa = profile.get("academic_background", {}).get("cgpa", 7.5) if isinstance(profile.get("academic_background"), dict) else 7.5
        
        if skill_count >= 5 or cgpa >= 8.5:
            return "intermediate"
        return "foundation"

    @classmethod
    def _handle_concept(cls, query: str, skill_name: str, language: str, level: str) -> Dict[str, Any]:
        title = f"Pedagogical Breakdown: {skill_name}"
        if level == "foundation":
            explanation = (
                f"### Intuitive Mental Model for {skill_name}\n\n"
                f"When working with **{skill_name}**, imagine how the data is stored linearly in physical RAM. "
                f"Instead of recomputing states redundantly, we maintain explicit pointers or states to traverse the space in **O(N)** time.\n\n"
                f"#### Core Rule to Remember:\n"
                f"1. **State Invariant**: At every step of iteration, know exactly what your pointers represent.\n"
                f"2. **Base Boundary**: Always check if the input array/container is empty or has a single element before moving.\n"
                f"3. **Termination Condition**: Ensure your loop condition (e.g. `left < right`) strictly progresses forward to avoid infinite loops."
            )
            code_example = (
                f"// Canonical {language} Template for {skill_name}\n"
                f"// Demonstrating invariant maintenance and safe two-pointer convergence\n"
                + cls._get_code_template(skill_name, language)
            )
            key_takeaways = [
                "Establish pointer invariants before writing the `while` loop.",
                "Always check array bounds: `arr.empty()` or `len(arr) == 0`.",
                "Draw the pointers on paper with sample inputs before coding."
            ]
        else:
            explanation = (
                f"### High-Performance Deep Dive: {skill_name}\n\n"
                f"In Tier-1 technical screenings, interviewers assess **asymptotic optimality**, **cache locality**, and **amortized complexity** for {skill_name}.\n\n"
                f"#### Algorithmic Invariants & Space/Time Tradeoffs:\n"
                f"- **Time Complexity**: Optimal O(N) or O(N log N) with monotonically moving bounds.\n"
                f"- **Auxiliary Space**: Strict O(1) in-place modification preferred over auxiliary allocation.\n"
                f"- **Cache Locality**: Contiguous array access pattern avoids L1/L2 cache misses compared to pointer-heavy nodes."
            )
            code_example = cls._get_code_template(skill_name, language)
            key_takeaways = [
                "Prove monotonicity: explain why the search window never backtracks unnecessarily.",
                "State time complexity in worst-case and space complexity including recursion call stack.",
                "Handle duplicate elements and potential 32-bit integer overflow edge cases."
            ]

        return {
            "title": title,
            "explanation": explanation,
            "code_example": code_example,
            "key_takeaways": key_takeaways,
            "recommended_practice": [
                f"Solve 3 medium {skill_name} problems with strict 25-minute timer",
                "Explain your approach out loud using the 'Think Aloud' protocol"
            ]
        }

    @classmethod
    def _handle_debug(cls, query: str, code: str, skill_name: str, language: str, level: str) -> Dict[str, Any]:
        title = f"Diagnostic & Fix: {skill_name} Code Snippet"
        
        # Detect common code smells or bugs
        diagnosis_points = []
        fixed_code = code
        
        if not code or len(code.strip()) < 10:
            fixed_code = cls._get_code_template(skill_name, language)
            diagnosis_points.append("No full code snippet was provided, so we generated a clean reference implementation.")
        else:
            code_lower = code.lower()
            if "<=" in code and ("arr.size()" in code or "len(" in code) and " - 1" not in code:
                diagnosis_points.append("Potential Off-by-One Buffer Overflow: looping up to `<= size` accesses out-of-bounds index.")
            if "while" in code_lower and ("left < right" in code_lower or "i < j" in code_lower):
                if "++" not in code and "+=" not in code and "+" not in code:
                    diagnosis_points.append("Infinite Loop Detected: loop variable is not updated within all conditional branches.")
            if "mid = (low + high) / 2" in code or "mid=(low+high)/2" in code:
                diagnosis_points.append("32-bit Integer Overflow: Replace `(low + high) / 2` with `low + (high - low) / 2`.")
            
            if not diagnosis_points:
                diagnosis_points.append("Check edge conditions: empty container, single-element input, all-duplicate array, negative integers.")

        explanation = (
            f"### Root-Cause Diagnosis\n\n"
            + "\n".join([f"- **Issue {i+1}**: {pt}" for i, pt in enumerate(diagnosis_points)]) +
            f"\n\n#### Recommended Best Practice in {language}:\n"
            f"Always write a quick 3-line sanity check at the top of your function for boundary inputs before initializing traversal state."
        )

        return {
            "title": title,
            "explanation": explanation,
            "code_example": fixed_code,
            "key_takeaways": [
                "Verify loop termination condition on both branches (`if` and `else`).",
                "Protect against integer overflow during index mid calculation.",
                "Trace with an array of size 1 and size 2 to confirm boundary correctness."
            ],
            "recommended_practice": [
                "Test against: `[]`, `[1]`, `[1, 1, 1]`, and negative numbers.",
                "Run through LeetCode / local test runner with extreme bounds."
            ]
        }

    @classmethod
    def _handle_interview(cls, query: str, skill_name: str, dream_role: str, language: str, level: str) -> Dict[str, Any]:
        return {
            "title": f"Tier-1 Interview Expectations: {skill_name}",
            "explanation": (
                f"### How Tier-1 Companies (Google, Microsoft, Amazon) Assess {skill_name}\n\n"
                f"For a target role of **{dream_role}**, interviewers will rarely give you a straightforward textbook problem. "
                f"Instead, they will present a real-world scenario (e.g., rate limiter, cache eviction, stream processing) and observe how you map it.\n\n"
                f"#### Common Interview Follow-Up Probes:\n"
                f"1. *'Can you reduce auxiliary space from O(N) to O(1)?'*\n"
                f"2. *'What happens if the stream is infinite or doesn't fit in RAM?'*\n"
                f"3. *'How does your solution behave under concurrency or multi-threading?'*"
            ),
            "code_example": cls._get_code_template(skill_name, language),
            "key_takeaways": [
                "Never write code immediately: spend the first 5 minutes discussing constraints & edge cases.",
                "State brute-force complexity before presenting the optimal solution.",
                "Dry-run your code manually with a small test case before saying 'I am done'."
            ],
            "recommended_practice": [
                f"Solve 2 timed problems from the {skill_name} track on NeetCode 150",
                "Practice writing clean production code without IDE autocompletion"
            ]
        }

    @classmethod
    def _handle_practice(cls, query: str, skill_name: str, language: str, level: str, current_week: int) -> Dict[str, Any]:
        return {
            "title": f"Targeted Practice Challenge for Week {current_week}: {skill_name}",
            "explanation": (
                f"### Selected Practice Challenge\n\n"
                f"Here is a curated challenge designed to test your mastery of **{skill_name}** at the **{level}** level.\n\n"
                f"**Problem Statement**: Given an input collection, design an in-place algorithm that satisfies the core invariants with O(1) extra memory.\n"
                f"- **Time Limit**: 25 minutes\n"
                f"- **Constraints**: Input length up to 10^5, values can be negative or duplicate."
            ),
            "code_example": cls._get_code_template(skill_name, language),
            "key_takeaways": [
                "Focus on getting a working optimal solution within 25 minutes.",
                "Commit your solution with test cases to your GitHub repository to earn verified CareerIndex points."
            ],
            "recommended_practice": [
                "Submit your solution URL in the Evidence Vault tab of this workspace.",
                "Earn up to +60 pts towards your CareerIndex."
            ]
        }

    @staticmethod
    def _get_code_template(skill_name: str, language: str) -> str:
        name_lower = skill_name.lower()
        if "c++" in language.lower():
            if "lru" in name_lower or "cache" in name_lower or "design" in name_lower:
                return (
                    "#include <unordered_map>\n"
                    "#include <list>\n\n"
                    "class LRUCache {\n"
                    "    int capacity;\n"
                    "    std::list<std::pair<int, int>> dll; // {key, value}\n"
                    "    std::unordered_map<int, std::list<std::pair<int, int>>::iterator> cache;\n\n"
                    "public:\n"
                    "    LRUCache(int cap) : capacity(cap) {}\n\n"
                    "    int get(int key) {\n"
                    "        if (cache.find(key) == cache.end()) return -1;\n"
                    "        dll.splice(dll.begin(), dll, cache[key]); // Move to MRU front in O(1)\n"
                    "        return cache[key]->second;\n"
                    "    }\n\n"
                    "    void put(int key, int value) {\n"
                    "        if (cache.find(key) != cache.end()) {\n"
                    "            cache[key]->second = value;\n"
                    "            dll.splice(dll.begin(), dll, cache[key]);\n"
                    "            return;\n"
                    "        }\n"
                    "        if (dll.size() == capacity) {\n"
                    "            int oldKey = dll.back().first;\n"
                    "            dll.pop_back(); // Evict LRU back\n"
                    "            cache.erase(oldKey);\n"
                    "        }\n"
                    "        dll.push_front({key, value});\n"
                    "        cache[key] = dll.begin();\n"
                    "    }\n"
                    "};\n"
                )
            return (
                "#include <vector>\n"
                "#include <algorithm>\n\n"
                "// Canonical Two-Pointer Convergence Pattern O(N)\n"
                "bool twoSumSorted(const std::vector<int>& nums, int target) {\n"
                "    int left = 0, right = nums.size() - 1;\n"
                "    while (left < right) {\n"
                "        long long sum = (long long)nums[left] + nums[right];\n"
                "        if (sum == target) return true;\n"
                "        else if (sum < target) left++;\n"
                "        else right--;\n"
                "    }\n"
                "    return false;\n"
                "}\n"
            )
        else: # Python
            return (
                "def two_sum_sorted(nums: list[int], target: int) -> bool:\n"
                "    \"\"\"Optimal O(N) Time, O(1) Auxiliary Space\"\"\"\n"
                "    left, right = 0, len(nums) - 1\n"
                "    while left < right:\n"
                "        curr_sum = nums[left] + nums[right]\n"
                "        if curr_sum == target:\n"
                "            return True\n"
                "        elif curr_sum < target:\n"
                "            left += 1\n"
                "        else:\n"
                "            right -= 1\n"
                "    return False\n"
            )

    @staticmethod
    def _get_relevant_resources(skill_name: str, category: str) -> List[Dict[str, str]]:
        name_lower = skill_name.lower()
        if "tree" in name_lower or "graph" in name_lower or "dsa" in name_lower or "linear" in name_lower:
            return [
                {"title": "Striver's A2Z DSA Sheet", "url": "https://takeuforward.org/strivers-a2z-dsa-course/strivers-a2z-dsa-course-sheet-2/", "type": "Curated Sheet"},
                {"title": "NeetCode 150 Practice", "url": "https://neetcode.io/practice", "type": "Interactive Problems"}
            ]
        elif "os" in name_lower or "operating" in name_lower:
            return [
                {"title": "Gate Smashers OS Lecture Series", "url": "https://youtube.com", "type": "Video Series"},
                {"title": "Galvin Operating Systems Concepts", "url": "https://os-book.com", "type": "Textbook"}
            ]
        return [
            {"title": "NITK Senior Placement Archive", "url": "https://github.com", "type": "Campus Notes"}
        ]

