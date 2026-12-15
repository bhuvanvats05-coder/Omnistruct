import re
from typing import Dict, Any, Tuple

class QueryClassifier:
    """
    Classifies student queries according to the Rukie Rule:
    - Tier 1: Small blockers (syntax, compilation error, git, CORS, setup) -> Instant Answer
    - Tier 2: Strategic/Personal (career path, project vs internship, cracking company X, advice) -> Ground Truth RAG / Senior Connect
    - Tier 3: Meta / Other (greetings, roadmap queries)
    """

    SMALL_BLOCKER_TRIGGERS = [
        r"merge conflict", r"git\b", r"cors\b", r"access-control-allow-origin",
        r"segmentation fault", r"segfault", r"null pointer", r"npm err",
        r"how do i structure", r"docker", r"syntax error", r"cannot find module",
        r"undefined is not", r"index out of bounds", r"memory leak", r"cmake",
        r"connection refused", r"port already in use", r"how to install",
        r"compile error", r"undefined reference"
    ]

    STRATEGIC_TRIGGERS = [
        r"crack", r"how to get into", r"interview", r"roadmap", r"which should i choose",
        r"internship vs project", r"microsoft", r"amazon", r"oracle", r"google",
        r"sde", r"gpa", r"cgpa", r"mechanical to sde", r"non-cs", r"placement",
        r"salary", r"package", r"striver", r"how many problems", r"resume review",
        r"how did seniors", r"referral", r"off campus", r"on campus"
    ]

    @classmethod
    def classify(cls, query: str) -> Dict[str, Any]:
        q_lower = query.strip().lower()

        # Check for small blocker
        blocker_hits = [trig for trig in cls.SMALL_BLOCKER_TRIGGERS if re.search(trig, q_lower)]
        strategic_hits = [trig for trig in cls.STRATEGIC_TRIGGERS if re.search(trig, q_lower)]

        if blocker_hits and len(blocker_hits) >= len(strategic_hits):
            return {
                "category": "small_blocker",
                "tier": 1,
                "confidence": 0.92,
                "matched_patterns": blocker_hits
            }
        
        if strategic_hits or len(q_lower.split()) > 3:
            return {
                "category": "strategic_decision",
                "tier": 2,
                "confidence": 0.88 if strategic_hits else 0.65,
                "matched_patterns": strategic_hits
            }

        return {
            "category": "general",
            "tier": 3,
            "confidence": 0.50,
            "matched_patterns": []
        }

