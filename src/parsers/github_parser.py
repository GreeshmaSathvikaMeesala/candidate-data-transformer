"""
GitHub profile REST API JSON parser.
"""

import json
from typing import List, Dict, Any
from src.parsers.base import BaseParser
from src.models import RawSourceRecord

class GitHubParser(BaseParser):
    def parse(self, content: str, source_name: str = "github_api") -> List[RawSourceRecord]:
        records = []
        if not content or not content.strip():
            return records
            
        try:
            data = json.loads(content)
        except Exception:
            return records
            
        profiles = data if isinstance(data, list) else [data]
        
        for idx, item in enumerate(profiles):
            if not isinstance(item, dict):
                continue
                
            login = item.get("login", "")
            full_name = item.get("name") or login
            email = item.get("email")
            bio = item.get("bio")
            location = item.get("location")
            blog = item.get("blog")
            html_url = item.get("html_url") or f"https://github.com/{login}" if login else None
            
            # Extract skills from repos / languages if present in payload
            skills = []
            if "languages" in item and isinstance(item["languages"], list):
                skills.extend(item["languages"])
            if "top_repositories" in item and isinstance(item["top_repositories"], list):
                for repo in item["top_repositories"]:
                    if isinstance(repo, dict) and repo.get("language"):
                        skills.append(repo["language"])
                        
            extracted = {
                "full_name": full_name,
                "email": email,
                "headline": bio,
                "location": location,
                "github_link": html_url,
                "portfolio_link": blog,
                "skills": list(set(skills))
            }
            
            extracted = {k: v for k, v in extracted.items() if v is not None and v != ""}
            
            records.append(RawSourceRecord(
                source_name=f"{source_name}_{login or idx+1}",
                source_type="unstructured",
                raw_data=item,
                extracted_fields=extracted
            ))
            
        return records
