"""
ATS JSON blob parser. Handles arbitrary key aliasing in ATS system exports.
"""

import json
from typing import List, Dict, Any
from src.parsers.base import BaseParser
from src.models import RawSourceRecord

class ATSJSONParser(BaseParser):
    def parse(self, content: str, source_name: str = "ats_json") -> List[RawSourceRecord]:
        records = []
        if not content or not content.strip():
            return records
            
        try:
            data = json.loads(content)
        except Exception:
            return records
            
        candidates_raw = data if isinstance(data, list) else [data]
        
        for idx, item in enumerate(candidates_raw):
            if not isinstance(item, dict):
                continue
                
            first = item.get("usr_first_name") or item.get("first_name") or item.get("given_name") or ""
            last = item.get("usr_last_name") or item.get("last_name") or item.get("family_name") or ""
            full_name = f"{first} {last}".strip() or item.get("candidate_name") or item.get("name")
            
            email = item.get("contact_email") or item.get("email_address") or item.get("email")
            phone = item.get("contact_phone") or item.get("phone_number") or item.get("mobile")
            
            # Handle work history
            work_history = []
            raw_work = item.get("work_history") or item.get("experiences") or item.get("jobs") or []
            if isinstance(raw_work, list):
                for w in raw_work:
                    if isinstance(w, dict):
                        work_history.append({
                            "company": w.get("organization") or w.get("company_name") or w.get("employer"),
                            "title": w.get("position_title") or w.get("job_title") or w.get("role"),
                            "start": w.get("start_date") or w.get("from"),
                            "end": w.get("end_date") or w.get("to"),
                            "summary": w.get("description") or w.get("responsibilities")
                        })
                        
            # Handle education
            education_history = []
            raw_edu = item.get("education_history") or item.get("academics") or item.get("schools") or []
            if isinstance(raw_edu, list):
                for ed in raw_edu:
                    if isinstance(ed, dict):
                        education_history.append({
                            "institution": ed.get("school_name") or ed.get("college") or ed.get("university"),
                            "degree": ed.get("degree_name") or ed.get("degree"),
                            "field": ed.get("major") or ed.get("field_of_study"),
                            "end_year": ed.get("graduation_year") or ed.get("year_completed")
                        })
                        
            # Skills
            skills = item.get("technical_skills") or item.get("tags") or item.get("skill_set") or item.get("skills") or []
            if isinstance(skills, str):
                skills = [s.strip() for s in skills.split(",") if s.strip()]
                
            extracted = {
                "full_name": full_name,
                "email": email,
                "phone": phone,
                "headline": item.get("headline_text") or item.get("summary_title"),
                "location": item.get("location_info") or item.get("address"),
                "skills": skills,
                "experience": work_history,
                "education": education_history,
                "years_experience": item.get("total_years_exp") or item.get("exp_years")
            }
            
            extracted = {k: v for k, v in extracted.items() if v is not None and v != ""}
            
            records.append(RawSourceRecord(
                source_name=f"{source_name}_candidate_{idx+1}",
                source_type="structured",
                raw_data=item,
                extracted_fields=extracted
            ))
            
        return records
