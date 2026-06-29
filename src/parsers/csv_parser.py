"""
Recruiter CSV export parser.
"""

import csv
import io
from typing import List, Dict, Any
from src.parsers.base import BaseParser
from src.models import RawSourceRecord

class RecruiterCSVParser(BaseParser):
    def parse(self, content: str, source_name: str = "recruiter_csv") -> List[RawSourceRecord]:
        records = []
        if not content or not content.strip():
            return records

        reader = csv.DictReader(io.StringIO(content.strip()))
        for idx, row in enumerate(reader):
            # Standardize row keys to lowercase stripped strings
            clean_row = {str(k).strip().lower(): str(v).strip() for k, v in row.items() if k and v}
            
            extracted = {
                "full_name": clean_row.get("name") or clean_row.get("full_name") or clean_row.get("candidate_name"),
                "email": clean_row.get("email") or clean_row.get("primary_email"),
                "phone": clean_row.get("phone") or clean_row.get("mobile") or clean_row.get("phone_number"),
                "headline": clean_row.get("headline") or clean_row.get("title"),
                "current_company": clean_row.get("current_company") or clean_row.get("company"),
                "current_title": clean_row.get("title") or clean_row.get("current_title") or clean_row.get("role"),
                "location": clean_row.get("location") or clean_row.get("city"),
                "years_experience": clean_row.get("years_experience") or clean_row.get("experience_years"),
                "skills": [s.strip() for s in clean_row.get("skills", "").split(",") if s.strip()] if "skills" in clean_row else []
            }
            
            # Remove None values
            extracted = {k: v for k, v in extracted.items() if v is not None and v != ""}
            
            records.append(RawSourceRecord(
                source_name=f"{source_name}_row_{idx+1}",
                source_type="structured",
                raw_data=dict(row),
                extracted_fields=extracted
            ))
            
        return records
