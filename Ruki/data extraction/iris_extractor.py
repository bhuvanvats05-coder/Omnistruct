import os
import glob
import json
import re
from bs4 import BeautifulSoup
from typing import List, Dict, Any

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))
DATA_DIR = os.path.join(PROJECT_ROOT, "data")

class IrisNITKExtractor:
    """
    Automated Data Extractor for IRIS NITK (iris.nitk.ac.in) Placement & CDC Experiences.
    Parses detailed Gyan reviews with exact sections:
    - Job Profile
    - Job Location
    - Selection Procedure
    - Your Way of Preparation
    - Overall Experience
    - Advice for the particular company
    - General Tips for Placement Season
    """

    def __init__(self, extraction_dir: str = SCRIPT_DIR):
        self.extraction_dir = extraction_dir

    def extract_from_scraped_json(self, json_path: str) -> List[Dict[str, Any]]:
        print(f"🔍 Parsing Scraped JSON: {os.path.basename(json_path)}")
        with open(json_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        records = []
        fields = [
            'Job Profile',
            'Job Location',
            'Selection Procedure (1st round, 2nd round, Complete Description)',
            'Your Way of Preparation',
            'Overall Experience',
            'Advice for the particular company',
            'General Tips for Placement Season'
        ]

        for item in data:
            comp = item.get("company", "NITK Recruiter")
            name = item.get("student_name", "NITK Senior")
            branch = item.get("branch", "Engineering")
            year = item.get("grad_year", "2026")
            degree = item.get("degree", "B Tech")
            full_text = item.get("full_experience_text", "")

            # Structured section extraction
            extracted_fields = {}
            for i, field in enumerate(fields):
                pattern = re.escape(field) + r'\s+(.*?)(?=(?:' + '|'.join([re.escape(f) for f in fields[i+1:]]) + r'|Warning|\Z))'
                m = re.search(pattern, full_text, re.DOTALL)
                if m:
                    extracted_fields[field] = m.group(1).strip()

            records.append({
                "student_name": name,
                "company": comp,
                "branch": branch,
                "grad_year": year,
                "degree": degree,
                "profile": extracted_fields.get("Job Profile", "SDE"),
                "location": extracted_fields.get("Job Location", "India"),
                "selection_procedure": extracted_fields.get("Selection Procedure (1st round, 2nd round, Complete Description)", ""),
                "preparation": extracted_fields.get("Your Way of Preparation", ""),
                "overall_experience": extracted_fields.get("Overall Experience", ""),
                "advice": extracted_fields.get("Advice for the particular company", ""),
                "general_tips": extracted_fields.get("General Tips for Placement Season", ""),
                "source": "iris_reviews_full.json"
            })

        print(f"  Successfully extracted {len(records)} detailed senior review entries with full sections!")
        return records

    def process_all_files(self) -> Dict[str, Any]:
        all_results = []
        scraped_jsons = glob.glob(os.path.join(self.extraction_dir, "*iris_reviews*.json"))
        for sj in scraped_jsons:
            all_results.extend(self.extract_from_scraped_json(sj))

        output_path = os.path.join(self.extraction_dir, "parsed_iris_data.json")
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(all_results, f, indent=2)

        print(f"\n✅ Total {len(all_results)} structured items saved to: {output_path}")
        return {
            "total_items": len(all_results),
            "output_file": output_path
        }

if __name__ == "__main__":
    extractor = IrisNITKExtractor()
    extractor.process_all_files()
