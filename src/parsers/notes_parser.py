"""
Recruiter notes free-text parser.
"""

import re
from typing import List, Dict, Any
from src.parsers.base import BaseParser
from src.models import RawSourceRecord

class RecruiterNotesParser(BaseParser):
    def parse(self, content: str, source_name: str = "recruiter_notes") -> List[RawSourceRecord]:
        records = []
        if not content or not content.strip():
            return records
            
        lines = [l.strip() for l in content.split("\n") if l.strip()]
        
        # Look for candidate name mention
        candidate_name = None
        for line in lines:
            match = re.search(r'(?:candidate|interviewed|spoke with|notes for)[:\s]+([A-Z][a-z]+\s+[A-Z][a-z]+)', line, re.IGNORECASE)
            if match:
                candidate_name = match.group(1)
                break
                
        # Extract mentioned skills
        keywords = ["Python", "Java", "C++", "React", "AWS", "Kubernetes", "Leadership", "System Design", "SQL"]
        skills = []
        for kw in keywords:
            if re.search(r'\b' + re.escape(kw) + r'\b', content, re.IGNORECASE):
                skills.append(kw)
                
        extracted = {
            "full_name": candidate_name,
            "headline": "Evaluated Candidate",
            "skills": skills,
            "notes_summary": lines[0] if lines else "Recruiter assessment"
        }
        
        extracted = {k: v for k, v in extracted.items() if v is not None and v != ""}
        
        records.append(RawSourceRecord(
            source_name=source_name,
            source_type="unstructured",
            raw_data={"notes": content},
            extracted_fields=extracted
        ))
        
        return records
