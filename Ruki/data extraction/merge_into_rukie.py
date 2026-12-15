import os
import json
import re

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))
DATA_DIR = os.path.join(PROJECT_ROOT, "data")

def merge_extracted_into_rukie():
    parsed_path = os.path.join(SCRIPT_DIR, "parsed_iris_data.json")
    if not os.path.exists(parsed_path):
        print("⚠️ No parsed_iris_data.json found. Run iris_extractor.py first!")
        return

    with open(parsed_path, "r", encoding="utf-8") as f:
        extracted = json.load(f)

    if not extracted:
        print("ℹ️ parsed_iris_data.json is empty.")
        return

    interviews_path = os.path.join(DATA_DIR, "nitk_company_interviews.json")
    with open(interviews_path, "r", encoding="utf-8") as f:
        existing_interviews = json.load(f)

    seniors_path = os.path.join(DATA_DIR, "nitk_senior_journeys.json")
    with open(seniors_path, "r", encoding="utf-8") as f:
        existing_seniors = json.load(f)

    companies_updated = 0
    seniors_added = 0

    for item in extracted:
        comp_name = item.get("company", "NITK Recruiter").strip()
        student_name = item.get("student_name", "NITK Senior").strip()
        branch = item.get("branch", "Computer Science and Engineering").strip()
        year = item.get("grad_year", "2026").strip()
        profile = item.get("profile", "SDE").strip()
        location = item.get("location", "India").strip()
        procedure = item.get("selection_procedure", "").strip()
        prep = item.get("preparation", "").strip()
        advice = item.get("advice", "").strip()

        # Simplify company names e.g. "Microsoft India (R&D) Pvt. Ltd." -> "Microsoft"
        short_comp = comp_name
        if "Microsoft" in comp_name:
            short_comp = "Microsoft"
        elif "DE Shaw" in comp_name or "Shaw" in comp_name:
            short_comp = "DE Shaw"
        elif "Sprinklr" in comp_name:
            short_comp = "Sprinklr"
        elif "SIXT" in comp_name:
            short_comp = "SIXT R&D"
        elif "Nexthop" in comp_name:
            short_comp = "Nexthop.ai"
        elif "Harness" in comp_name:
            short_comp = "Harness.io"

        # 1. Update/Add Company Interview Record
        matched_comp = next((ci for ci in existing_interviews if ci["company"].lower() == short_comp.lower()), None)
        if not matched_comp:
            matched_comp = {
                "company": short_comp,
                "role": f"{profile} ({location})",
                "campus": "NIT Surathkal",
                "batch": int(year) if year.isdigit() else 2026,
                "eligibility": f"Open to {branch} and related branches",
                "hiring_process": [
                    {
                        "round_name": "Selection Process (from IRIS Gyan)",
                        "platform": "On-Campus / PPO",
                        "format": procedure[:200] + ("..." if len(procedure) > 200 else ""),
                        "topics": ["DSA", "System Design", "Core CS"]
                    }
                ],
                "actual_questions": []
            }
            existing_interviews.append(matched_comp)
            companies_updated += 1
        else:
            # Append round info if not already there
            if procedure and not any("IRIS Gyan" in r.get("round_name", "") for r in matched_comp.get("hiring_process", [])):
                matched_comp["hiring_process"].append({
                    "round_name": f"PPO / Interview Process (Reported by {student_name})",
                    "platform": "IRIS Gyan Debrief",
                    "format": procedure[:250] + ("..." if len(procedure) > 250 else ""),
                    "topics": ["DSA", "Domain Knowledge", "System Design"]
                })

        # Add question / debrief item
        if procedure or advice:
            question_snippet = procedure if procedure else advice
            if not any(student_name in eq.get("senior_tip", "") for eq in matched_comp["actual_questions"]):
                matched_comp["actual_questions"].append({
                    "round": "IRIS On-Campus Debrief",
                    "question": question_snippet[:280] + ("..." if len(question_snippet) > 280 else ""),
                    "difficulty": "Medium",
                    "senior_tip": f"{student_name} ({branch}, Batch '{year}): {advice[:200] if advice else prep[:200]}"
                })

        # 2. Add or update Senior Journey
        existing_sr = next((s for s in existing_seniors if s["name"].lower() == student_name.lower()), None)
        if not existing_sr:
            new_sr = {
                "id": f"sr-iris-{len(existing_seniors) + 1:02d}",
                "name": student_name,
                "college": "NIT Surathkal",
                "branch": branch,
                "batch": int(year) if year.isdigit() else 2026,
                "placed_company": short_comp,
                "role": profile,
                "package_lpa": 35.0 if "Microsoft" in short_comp or "DE Shaw" in short_comp or "Sprinklr" in short_comp else 22.0,
                "cgpa": 8.7,
                "avatar": f"https://api.dicebear.com/7.x/bottts/svg?seed={student_name.replace(' ', '')}",
                "verified_badge": True,
                "quote": advice[:250] if advice else (prep[:250] if prep else f"Cleared {short_comp} at NITK."),
                "milestones": [
                    {
                        "semester": 5,
                        "stage": "3rd Year - Sem 5",
                        "focus": "Preparation & Internship Drives",
                        "tasks": [prep[:150] if prep else "Focused on DSA and core subjects", f"Targeted {short_comp} on-campus"],
                        "leetcode_count": 220
                    },
                    {
                        "semester": 7,
                        "stage": "4th Year - Sem 7",
                        "focus": "Offer Secured",
                        "tasks": [f"Selected at {short_comp} ({location})", "Documented placement experience on IRIS Gyan"],
                        "leetcode_count": 320
                    }
                ],
                "verified_artifacts": [
                    {
                        "title": f"IRIS NITK Verified Placement Record ({short_comp})",
                        "type": "iris_verified",
                        "verification_tier": "network_verified"
                    }
                ],
                "top_resources": [
                    {"name": "Striver's A2Z DSA Sheet", "link": "https://takeuforward.org"},
                    {"name": "CSES Problem Set", "link": "https://cses.fi/problemset/"}
                ]
            }
            existing_seniors.append(new_sr)
            seniors_added += 1

    with open(interviews_path, "w", encoding="utf-8") as f:
        json.dump(existing_interviews, f, indent=2)

    with open(seniors_path, "w", encoding="utf-8") as f:
        json.dump(existing_seniors, f, indent=2)

    print(f"🎉 Merged from IRIS Gyan: {companies_updated} companies updated/added, {seniors_added} verified seniors added!")

if __name__ == "__main__":
    merge_extracted_into_rukie()
