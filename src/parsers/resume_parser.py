"""
Resume prose parser extracting candidate contact details, skills, and work history from plain text.
"""

import re
from typing import List, Dict, Any
from src.parsers.base import BaseParser
from src.models import RawSourceRecord

KNOWN_SKILLS_DB = [
    "Python", "JavaScript", "TypeScript", "React", "Node.js", "C++", "Java", "Go", "Rust",
    "SQL", "PostgreSQL", "MongoDB", "Docker", "Kubernetes", "AWS", "GCP", "GraphQL", "REST APIs"
]

class ResumeParser(BaseParser):
    def parse(self, content: str, source_name: str = "resume_text") -> List[RawSourceRecord]:
        records = []
        if not content or not content.strip():
            return records
            
        lines = [line.strip() for line in content.split("\n") if line.strip()]
        if not lines:
            return records
            
        # 1. Extract Full Name (assume first prominent non-header line)
        full_name = lines[0] if len(lines[0].split()) <= 4 else "Unknown Candidate"
        
        # 2. Extract Email using regex
        emails = re.findall(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', content)
        primary_email = emails[0] if emails else None
        
        # 3. Extract Phone using regex
        phones = re.findall(r'\(?\+?\d{1,4}\)?[\s.-]?\(?\d{1,4}\)?[\s.-]?\d{3,4}[\s.-]?\d{3,4}', content)
        primary_phone = phones[0] if phones else None
        
        # 4. Extract Links (LinkedIn, GitHub)
        linkedin = None
        github = None
        urls = re.findall(r'https?://[^\s,]+', content)
        for url in urls:
            if "linkedin.com" in url:
                linkedin = url
            elif "github.com" in url:
                github = url
                
        # 5. Extract Skills (Keyword matching)
        found_skills = []
        for skill in KNOWN_SKILLS_DB:
            pattern = r'\b' + re.escape(skill) + r'\b'
            if re.search(pattern, content, re.IGNORECASE):
                found_skills.append(skill)
                
        # 6. Headline extraction (heuristic: look for second line or section title)
        headline = lines[1] if len(lines) > 1 and len(lines[1].split()) < 8 and "@" not in lines[1] else "Software Engineer"
        
        # 7. Extract Experience (heuristic pattern matching)
        experience = []
        exp_pattern = r'([^\n\r-]+)\s*-\s*([^\n\r\(\)]+)\s*\((\d{4}-\d{2})\s+(?:to|-)\s+(\d{4}-\d{2}|Present)\)'
        exp_matches = re.findall(exp_pattern, content)
        for match in exp_matches:
            comp, tit, st, nd = match
            experience.append({
                "company": comp.strip(),
                "title": tit.strip(),
                "start": st.strip(),
                "end": nd.strip(),
                "summary": "Extracted from resume work history."
            })

        extracted = {
            "full_name": full_name,
            "email": primary_email,
            "phone": primary_phone,
            "headline": headline,
            "linkedin_link": linkedin,
            "github_link": github,
            "skills": found_skills,
            "experience": experience
        }
        
        extracted = {k: v for k, v in extracted.items() if v is not None and v != ""}
        
        records.append(RawSourceRecord(
            source_name=source_name,
            source_type="unstructured",
            raw_data={"raw_text_length": len(content)},
            extracted_fields=extracted
        ))
        
        return records
