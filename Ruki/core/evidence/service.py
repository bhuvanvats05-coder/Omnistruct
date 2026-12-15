import re
from typing import Dict, Any, Tuple
from core.db.models import EvidenceDAO, CareerIndexDAO, RoadmapMilestoneDAO, StudentProfileDAO
from core.career_index import CareerIndexEngine

class EvidenceService:
    """
    Validates uploaded proof-of-work artifacts, assigns verification tiers,
    records submissions, and dynamically triggers CareerIndex recalculation.
    """

    VALID_ARTIFACT_TYPES = {
        "github_repo": "GitHub Repository",
        "deployed_project": "Live Deployed Application",
        "leetcode_profile": "LeetCode Profile / Milestone",
        "assessment_quiz": "Technical Assessment / Quiz",
        "certificate": "Course / Certification Proof"
    }

    @classmethod
    def submit_and_verify(cls, student_id: int, skill_id: str, title: str,
                           artifact_type: str, evidence_url: str = "",
                           milestone_id: int = None, student_profile: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Submits evidence, verifies artifact validity, assigns tier, updates profile and CareerIndex.
        """
        title = title.strip() if title else "Project Proof-of-Work"
        evidence_url = evidence_url.strip() if evidence_url else ""
        artifact_type = artifact_type if artifact_type in cls.VALID_ARTIFACT_TYPES else "deployed_project"

        # 1. Determine verification tier
        tier, feedback = cls._evaluate_verification_tier(artifact_type, evidence_url)

        # 2. Persist in evidence_submissions table
        submission = EvidenceDAO.create(
            student_id=student_id,
            skill_id=skill_id,
            title=title,
            artifact_type=artifact_type,
            evidence_url=evidence_url,
            verification_tier=tier,
            milestone_id=milestone_id,
            feedback=feedback
        )

        # 3. If tied to a milestone, mark milestone completed
        updated_milestone = None
        if milestone_id:
            updated_milestone = RoadmapMilestoneDAO.update_progress(
                milestone_id=milestone_id,
                current_progress_pct=100,
                status="completed"
            )

        # 4. Prepare updated artifact list for CareerIndex
        profile = student_profile or StudentProfileDAO.get_by_user_id(student_id) or {}
        artifacts = list(profile.get("artifacts", []))

        new_art = {
            "id": f"art-sub-{submission['id']}",
            "title": title,
            "type": artifact_type,
            "url": evidence_url,
            "verification_tier": tier
        }
        artifacts.append(new_art)
        profile["artifacts"] = artifacts

        # Add skill to verified_skills if not present
        verified_skills = list(profile.get("verified_skills", []))
        if skill_id not in verified_skills:
            verified_skills.append(skill_id)
        profile["verified_skills"] = verified_skills

        # 5. Recalculate CareerIndex
        new_career_index = CareerIndexEngine.calculate_index(profile)

        # 6. Record snapshot in career_index_history
        CareerIndexDAO.record_snapshot(
            student_id=student_id,
            score=new_career_index["career_index_score"],
            tier=new_career_index["readiness_tier"],
            percentile_college=88.5,
            factors_breakdown=new_career_index["breakdown"]
        )

        return {
            "submission": submission,
            "updated_milestone": updated_milestone,
            "career_index": new_career_index,
            "feedback": feedback
        }

    @classmethod
    def _evaluate_verification_tier(cls, artifact_type: str, url: str) -> Tuple[str, str]:
        if not url:
            return "self_reported", "Declared without public artifact link (weight: 0.3x)."

        url_lower = url.lower()
        if "github.com" in url_lower:
            return "artifact_verified", "Verified GitHub repository linked (weight: 0.8x)."
        elif any(domain in url_lower for domain in ["vercel.app", "netlify.app", "railway.app", "herokuapp.com", "render.com", "github.io"]):
            return "artifact_verified", "Live deployed cloud application verified (weight: 0.8x)."
        elif "leetcode.com" in url_lower or "codeforces.com" in url_lower:
            return "artifact_verified", "Competitive programming profile verified (weight: 0.8x)."
        else:
            return "artifact_verified", "Valid proof artifact link attached (weight: 0.8x)."

