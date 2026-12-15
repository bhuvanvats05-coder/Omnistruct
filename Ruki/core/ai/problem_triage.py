from typing import Dict, Any, Optional
from core.classifier import QueryClassifier
from core.ai.network_matcher import NetworkMatcher
from core.db.models import HelpRequestDAO, StudentProfileDAO, SkillDAO

class ProblemTriageEngine:
    """
    Orchestrates the 6-Step Escalation Workflow with Honest Silence:
    Step 1: Understand Issue
    Step 2: Attempt Direct Solution
    Step 3: Honest Silence & Explainable Network Search
    Step 4: Consent-Gated Help Request Formulation
    Step 5: Collect Asynchronous Mentor Advice
    Step 6: Direct 1:1 Escalation
    """

    @classmethod
    def process_student_query(cls, student_id: int, query: str,
                              code_snippet: str = "",
                              student_profile: Optional[Dict[str, Any]] = None,
                              skill_id: str = "mod_2",
                              force_escalate: bool = False) -> Dict[str, Any]:
        """
        Processes a student query through the 6-step escalation pipeline.
        """
        from core.strategic_advisor import StrategicAdvisor

        profile = student_profile or StudentProfileDAO.get_by_user_id(student_id) or {}
        query_text = (query or "").strip()

        # Step 1: Understand problem via QueryClassifier
        classification = QueryClassifier.classify(query_text)
        tier = classification["tier"]

        # Step 2: Attempt Direct Solution if Tier 1 or Tier 2
        # Check if query asks for personal mentor judgment, referral, or subjective offer decisions
        query_lower = query_text.lower()
        subjective_triggers = [
            "mentor", "senior", "referral", "talk to", "connect with", "negotiat",
            "should i pick", "should i accept", "which team", "choose between",
            "ppo or", "accept or", "offer vs", "career dilemma", "sit for"
        ]
        wants_mentor = force_escalate or any(w in query_lower for w in subjective_triggers)

        advisor = StrategicAdvisor()
        if not wants_mentor:
            if tier == 1:
                direct_res = advisor.answer_query(query_text, student_profile=profile)
                if direct_res.get("tier") == 1:
                    return {
                        "escalation_step": 2,
                        "resolution_type": "direct_automated_solution",
                        "tier": 1,
                        "result": direct_res
                    }
            elif tier == 2:
                direct_res = advisor.answer_query(query_text, student_profile=profile)
                # If strategic advisor returned a verified answer with citations or skill card
                if direct_res.get("type") in ["strategic_verified_answer", "skill_card_recommendation"]:
                    return {
                        "escalation_step": 2,
                        "resolution_type": "direct_automated_solution",
                        "tier": 2,
                        "result": direct_res
                    }

        # Step 3: Honest Silence & Explainable Network Search (Tier 3)
        honest_silence_reason = (
            f"This inquiry requires nuanced, human-level judgment from someone who has navigated "
            f"this exact path at your target company. Rather than providing generic AI guesses, "
            f"we are escalating to an authentic verified senior mentor from our campus network."
        )

        # Detect technical problem skill domain from query
        detected_skill = skill_id
        q_lower = query_text.lower()
        for sid, kws in NetworkMatcher.SKILL_KEYWORD_MAP.items():
            if any(kw in q_lower for kw in kws):
                detected_skill = sid
                break

        match_result = NetworkMatcher.match_mentor(
            student_profile=profile,
            skill_id=detected_skill,
            query=query_text
        )
        matched_mentor = match_result["matched_mentor"]
        match_rationale = match_result["match_rationale"]

        # Step 4: Formulate structured help request (Consent-Gated)
        formulation = NetworkMatcher.formulate_help_request(
            student_profile=profile,
            mentor_info=matched_mentor,
            problem_summary=query_text,
            attempts_log=code_snippet
        )

        # Ensure valid foreign-key skill_id
        valid_skill = detected_skill if SkillDAO.get_by_id(detected_skill) else "mod_2"
        if not SkillDAO.get_by_id(valid_skill):
            all_s = SkillDAO.get_all()
            valid_skill = all_s[0]["id"] if all_s else "mod_2"

        # Persist pending consent in help_requests table
        created_req = HelpRequestDAO.create(
            student_id=student_id,
            skill_id=valid_skill,
            summary=query_text,
            attempts_log=code_snippet,
            matched_mentor_id=matched_mentor["id"],
            match_rationale=match_rationale,
            formulated_request=formulation["formulated_request"]
        )

        return {
            "escalation_step": 4,
            "resolution_type": "honest_silence_escalation",
            "tier": 3,
            "honest_silence_message": honest_silence_reason,
            "matched_mentor": matched_mentor,
            "match_rationale": match_rationale,
            "detected_skill_id": valid_skill,
            "help_request": created_req,
            "formulated_request": formulation["formulated_request"],
            "consent_required": True
        }

    @classmethod
    def grant_consent_and_dispatch(cls, request_id: int) -> Dict[str, Any]:
        """
        Step 5: Student grants consent; request status moves to dispatched_to_mentor.
        """
        updated = HelpRequestDAO.grant_consent(request_id)
        return {
            "escalation_step": 5,
            "status": "dispatched_to_mentor",
            "message": "Your request has been delivered to your matched senior mentor. You will be notified when advice is posted.",
            "request": updated
        }

    @classmethod
    def mentor_submit_advice(cls, request_id: int, advice_text: str,
                             direct_connect_url: str = None) -> Dict[str, Any]:
        """
        Step 5 & 6: Mentor submits advice and optional 1:1 contact channel.
        """
        updated = HelpRequestDAO.submit_mentor_response(
            request_id=request_id,
            mentor_response=advice_text,
            direct_connect_url=direct_connect_url
        )
        return {
            "escalation_step": 6,
            "status": "resolved",
            "message": "Advice successfully recorded and delivered to student.",
            "request": updated
        }
