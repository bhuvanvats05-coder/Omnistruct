import re
import os
import zlib

KNOWN_SKILLS = {
    # Languages
    "c++": "C++", "cpp": "C++", "c": "C", "python": "Python", "java": "Java",
    "javascript": "JavaScript", "typescript": "TypeScript", "golang": "Go", "go": "Go",
    "rust": "Rust", "ruby": "Ruby", "php": "PHP", "swift": "Swift", "kotlin": "Kotlin",
    "c#": "C#", "csharp": "C#",
    # DSA & Core CS
    "dsa": "Data Structures & Algorithms", "data structures": "Data Structures & Algorithms",
    "algorithms": "Data Structures & Algorithms", "oop": "Object-Oriented Programming",
    "dbms": "DBMS", "sql": "SQL", "mysql": "MySQL", "postgresql": "PostgreSQL",
    "mongodb": "MongoDB", "redis": "Redis", "operating systems": "Operating Systems",
    "computer networks": "Computer Networks", "system design": "System Design",
    "low level design": "Low-Level Design", "lld": "Low-Level Design",
    "high level design": "High-Level Design", "hld": "High-Level Design",
    # Web & Frameworks
    "react": "React", "react.js": "React", "node.js": "Node.js", "nodejs": "Node.js",
    "express": "Express.js", "django": "Django", "flask": "Flask", "fastapi": "FastAPI",
    "spring boot": "Spring Boot", "spring": "Spring Boot", "angular": "Angular",
    "vue": "Vue.js", "next.js": "Next.js", "nextjs": "Next.js", "graphql": "GraphQL",
    "rest api": "RESTful APIs", "rest": "RESTful APIs",
    # Cloud & DevOps
    "docker": "Docker", "kubernetes": "Kubernetes", "aws": "AWS", "azure": "Azure",
    "gcp": "Google Cloud Platform", "ci/cd": "CI/CD", "git": "Git", "github": "GitHub",
    "linux": "Linux",
    # ML / Data Science
    "machine learning": "Machine Learning", "deep learning": "Deep Learning",
    "nlp": "Natural Language Processing", "computer vision": "Computer Vision",
    "tensorflow": "TensorFlow", "pytorch": "PyTorch", "scikit-learn": "scikit-learn",
    "pandas": "Pandas", "numpy": "NumPy"
}

def match_skill_in_text(pattern, text_lower):
    """Accurately match skill names including punctuation symbols like C++, C#, .NET."""
    regex = r"(?:^|[\s,;:(/\[])" + re.escape(pattern) + r"(?=[\s,;:.)/\]]|$)"
    return bool(re.search(regex, text_lower))

class ResumeParser:
    @staticmethod
    def extract_text_from_file(file_path, content_bytes=None):
        """Extract text from PDF, TXT, or Markdown file using standard library only."""
        if content_bytes is None:
            with open(file_path, "rb") as f:
                content_bytes = f.read()

        ext = os.path.splitext(file_path)[1].lower() if file_path else ""

        if ext == ".pdf" or (content_bytes and content_bytes[:4] == b"%PDF"):
            return ResumeParser._extract_text_from_pdf(content_bytes)
        else:
            try:
                return content_bytes.decode("utf-8", errors="replace")
            except Exception:
                return content_bytes.decode("latin-1", errors="replace")

    @staticmethod
    def _extract_text_from_pdf(pdf_bytes):
        """Pure-Python flate-decode stream text extractor for PDF documents."""
        text_chunks = []

        # Find all FlateDecode streams
        stream_matches = re.finditer(b"stream[\r\n]+(.*?)[\r\n]+endstream", pdf_bytes, re.DOTALL)
        for match in stream_matches:
            raw_stream = match.group(1)
            decompressed = None
            try:
                decompressed = zlib.decompress(raw_stream)
            except Exception:
                try:
                    decompressed = zlib.decompress(raw_stream, -zlib.MAX_WBITS)
                except Exception:
                    pass

            if decompressed:
                # 1. Text within ( ... ) Tj
                tjs = re.findall(rb"\((.*?)\)\s*Tj", decompressed)
                for t in tjs:
                    try:
                        decoded = t.decode("latin-1", errors="ignore")
                        decoded = decoded.replace(r"\)", ")").replace(r"\(", "(")
                        text_chunks.append(decoded)
                    except Exception:
                        pass

                # 2. Text in arrays [ (a) 120 (b) ] TJ
                array_tjs = re.findall(rb"\[(.*?)\]\s*TJ", decompressed)
                for arr in array_tjs:
                    sub_t = re.findall(rb"\((.*?)\)", arr)
                    combined = "".join(x.decode("latin-1", errors="ignore").replace(r"\)", ")").replace(r"\(", "(") for x in sub_t)
                    text_chunks.append(combined)

        extracted = " ".join(text_chunks).strip()
        # Fallback if stream extraction resulted in very short text (e.g. uncompressed PDF)
        if len(extracted) < 50:
            raw_strings = re.findall(rb"\((.*?)\)", pdf_bytes)
            extracted = " ".join(s.decode("latin-1", errors="ignore") for s in raw_strings if len(s) > 2)

        return re.sub(r"\s+", " ", extracted)

    @classmethod
    def parse_resume(cls, raw_text, student_target_role="SDE"):
        """Extract structured entities and run the claim auditor on extracted items."""
        text_lower = raw_text.lower()

        # 1. Extract Education
        education = cls._extract_education(raw_text)

        # 2. Extract Skills
        found_skills = set()
        for pattern, canonical_name in KNOWN_SKILLS.items():
            if match_skill_in_text(pattern, text_lower):
                found_skills.add(canonical_name)
        skills_list = sorted(list(found_skills))

        # 3. Extract Links & Evidence
        github_links = re.findall(r"https?://(?:www\.)?github\.com/[a-zA-Z0-9_\-]+(?:/[a-zA-Z0-9_\-]+)?", raw_text)
        linkedin_links = re.findall(r"https?://(?:www\.)?linkedin\.com/in/[a-zA-Z0-9_\-]+", raw_text)
        leetcode_links = re.findall(r"https?://(?:www\.)?leetcode\.com/[a-zA-Z0-9_\-]+", raw_text)
        deployed_links = re.findall(r"https?://[a-zA-Z0-9_\-]+\.(?:vercel\.app|netlify\.app|railway\.app|herokuapp\.com|render\.com|github\.io)", raw_text)

        # 4. Extract Projects
        projects = cls._extract_projects(raw_text, github_links, deployed_links)

        # 5. Extract Experience / Internships
        experience = cls._extract_experience(raw_text)

        # 6. Run Claim Auditor
        audit_flags = cls._audit_claims(
            raw_text=raw_text,
            skills=skills_list,
            projects=projects,
            github_links=github_links,
            leetcode_links=leetcode_links,
            deployed_links=deployed_links,
            target_role=student_target_role
        )

        return {
            "education": education,
            "skills": skills_list,
            "projects": projects,
            "experience": experience,
            "evidence_links": {
                "github": list(set(github_links)),
                "linkedin": list(set(linkedin_links)),
                "leetcode": list(set(leetcode_links)),
                "deployed": list(set(deployed_links))
            },
            "audit_flags": audit_flags
        }

    @staticmethod
    def _extract_education(text):
        college = "NIT Surathkal" if "surathkal" in text.lower() or "nitk" in text.lower() else "University / Institute"
        # Search for CGPA / GPA / Percentage
        cgpa = None
        cgpa_match = re.search(r"(?:cgpa|gpa|pointer)\s*[:=-]?\s*([0-9]\.[0-9]{1,2}|10(?:\.0)?)", text, re.IGNORECASE)
        if cgpa_match:
            try:
                cgpa = float(cgpa_match.group(1))
            except ValueError:
                pass
        else:
            # Look for /10.0 scale
            slash_match = re.search(r"([0-9]\.[0-9]{1,2})\s*/\s*10(?:\.0)?", text)
            if slash_match:
                try:
                    cgpa = float(slash_match.group(1))
                except ValueError:
                    pass

        # Search for Year of Graduation
        grad_year = None
        year_match = re.search(r"\b(202[3-8])\b", text)
        if year_match:
            grad_year = int(year_match.group(1))

        # Degree
        degree = "B.Tech"
        if re.search(r"\b(b\.?tech|bachelor of technology|b\.?e)\b", text, re.IGNORECASE):
            degree = "B.Tech"
        elif re.search(r"\b(m\.?tech|master of technology|m\.?s)\b", text, re.IGNORECASE):
            degree = "M.Tech"

        # Department
        branch = "Computer Science and Engineering"
        if re.search(r"\b(computer science|cse|cs)\b", text, re.IGNORECASE):
            branch = "Computer Science and Engineering"
        elif re.search(r"\b(information technology|it)\b", text, re.IGNORECASE):
            branch = "Information Technology"
        elif re.search(r"\b(electronics|ece)\b", text, re.IGNORECASE):
            branch = "Electronics and Communication"

        return {
            "college": college,
            "degree": degree,
            "branch": branch,
            "cgpa": cgpa,
            "graduation_year": grad_year
        }

    @staticmethod
    def _extract_projects(text, github_links, deployed_links):
        """Extract project highlights with associated links."""
        projects = []
        # Find sections starting with 'Projects' or 'Academic Projects'
        proj_section = ""
        match = re.search(r"(?:projects|academic projects|key projects)(.*?)(?:experience|education|skills|certifications|achievements|$)", text, re.IGNORECASE | re.DOTALL)
        if match:
            proj_section = match.group(1)
        else:
            proj_section = text

        # Look for bullet points or project headers
        candidates = re.split(r"\n\s*[-•*]\s*|\n(?=[A-Z][A-Za-z0-9\s]{3,30}:)", proj_section)
        for cand in candidates:
            cand = cand.strip()
            if len(cand) > 30:
                # Extract probable title from beginning
                first_line = cand.split("\n")[0].split(":")[0].strip()
                if len(first_line) < 50:
                    matched_gh = [gh for gh in github_links if gh.lower() in cand.lower()]
                    projects.append({
                        "title": first_line,
                        "description": cand[:250] + ("..." if len(cand) > 250 else ""),
                        "github_url": matched_gh[0] if matched_gh else None,
                        "verified_by_code": bool(matched_gh)
                    })

        if not projects and github_links:
            for gh in github_links:
                repo_name = gh.rstrip("/").split("/")[-1].replace("-", " ").title()
                projects.append({
                    "title": repo_name,
                    "description": f"Repository extracted from resume: {gh}",
                    "github_url": gh,
                    "verified_by_code": True
                })

        return projects[:6]

    @staticmethod
    def _extract_experience(text):
        """Extract internship and work experience."""
        experience = []
        match = re.search(r"(?:work experience|experience|internships)(.*?)(?:projects|education|skills|certifications|achievements|$)", text, re.IGNORECASE | re.DOTALL)
        if match:
            sec = match.group(1)
            lines = [l.strip() for l in sec.split("\n") if len(l.strip()) > 15]
            for l in lines[:4]:
                experience.append({"summary": l})
        return experience

    @staticmethod
    def _audit_claims(raw_text, skills, projects, github_links, leetcode_links, deployed_links, target_role="SDE"):
        """
        Audit student claims against verified artifacts.
        Flags:
        - Claims without proof-of-work (e.g. advanced skills with no repos or demos).
        - Core requirements missing for target role.
        - High-volume LeetCode claims without verifiable profile.
        """
        flags = []
        text_lower = raw_text.lower()

        # 1. Advanced Architecture / Distributed Systems Claim without repo
        if ("distributed systems" in text_lower or "microservices" in text_lower or "kafka" in text_lower):
            has_relevant_project = any("distributed" in p.get("description", "").lower() or "microservice" in p.get("description", "").lower() for p in projects)
            if not has_relevant_project or not github_links:
                flags.append({
                    "type": "unverified_claim",
                    "claim": "Distributed Systems / Microservices architecture experience",
                    "issue": "Claimed distributed architecture skills without verifiable GitHub repository or architecture documentation.",
                    "severity": "medium",
                    "verification_needed": "Provide a GitHub repository with docker-compose or multi-service architecture diagram."
                })

        # 2. Machine Learning / Deep Learning without deployed model or dataset proof
        if ("deep learning" in text_lower or "neural network" in text_lower or "computer vision" in text_lower):
            has_ml_proof = any("model" in p.get("description", "").lower() or "accuracy" in p.get("description", "").lower() for p in projects)
            if not has_ml_proof:
                flags.append({
                    "type": "unverified_claim",
                    "claim": "Deep Learning / Neural Networks expertise",
                    "issue": "Listed deep learning competencies without model evaluation metrics, dataset citation, or live inference repo.",
                    "severity": "medium",
                    "verification_needed": "Upload Jupyter notebook or GitHub repo showing training pipeline and test set accuracy."
                })

        # 3. Competitive Programming claims without link
        lc_number_match = re.search(r"(\d{2,4})\s*(?:\+|plus)?\s*(?:problems|questions)?\s*(?:on\s*)?(?:leetcode|codeforces|codechef)", text_lower)
        if lc_number_match and not leetcode_links:
            count = lc_number_match.group(1)
            flags.append({
                "type": "unverified_claim",
                "claim": f"{count}+ Competitive Programming problems solved",
                "issue": f"Resume mentions {count}+ solved problems, but does not include a verifiable LeetCode or Codeforces profile URL.",
                "severity": "high",
                "verification_needed": "Link public LeetCode handle so Rukie can verify problem distribution."
            })

        # 4. Check Core SDE Foundations for Target Role
        if target_role.upper() in ["SDE", "SOFTWARE DEVELOPMENT ENGINEER", "BACKEND"]:
            if "Data Structures & Algorithms" not in skills and "C++" not in skills and "Java" not in skills:
                flags.append({
                    "type": "skill_gap",
                    "claim": "SDE Readiness",
                    "issue": "No explicit core DSA language (C++ or Java) or DSA coursework highlighted.",
                    "severity": "high",
                    "verification_needed": "Confirm primary language for technical coding interviews."
                })

            if "DBMS" not in skills and "SQL" not in skills:
                flags.append({
                    "type": "skill_gap",
                    "claim": "Backend / Database Readiness",
                    "issue": "Relational databases / SQL not listed on resume. Required for 100% of campus SDE OAs.",
                    "severity": "medium",
                    "verification_needed": "Complete DBMS & SQL practice module."
                })

        # 5. Full-Stack claim without deployed URL
        if ("full stack" in text_lower or "full-stack" in text_lower) and not deployed_links:
            flags.append({
                "type": "unverified_claim",
                "claim": "Full-Stack Development experience",
                "issue": "Full-stack projects listed without live deployed URL (e.g. Vercel, Netlify, Railway). Recruiter visibility drops 60% without live links.",
                "severity": "low",
                "verification_needed": "Deploy frontend and backend to free hosting tiers and attach live URLs."
            })

        return flags
