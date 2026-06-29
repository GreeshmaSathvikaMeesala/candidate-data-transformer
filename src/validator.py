"""
Schema validation module for verifying canonical candidate output and projected payloads.
"""

from typing import Dict, Any, List, Tuple

DEFAULT_CANONICAL_REQUIRED_FIELDS = [
    "candidate_id", "full_name", "emails", "phones", 
    "location", "links", "skills", "provenance", "overall_confidence"
]

class SchemaValidator:
    @staticmethod
    def validate_canonical(data: Dict[str, Any]) -> Tuple[bool, List[str]]:
        errors = []
        if not isinstance(data, dict):
            return False, ["Canonical output must be a JSON dictionary."]
            
        for req in DEFAULT_CANONICAL_REQUIRED_FIELDS:
            if req not in data:
                errors.append(f"Missing required field '{req}' in canonical profile.")
                
        if "emails" in data and not isinstance(data["emails"], list):
            errors.append("Field 'emails' must be a list.")
        if "phones" in data and not isinstance(data["phones"], list):
            errors.append("Field 'phones' must be a list.")
        if "skills" in data and not isinstance(data["skills"], list):
            errors.append("Field 'skills' must be a list.")
            
        return len(errors) == 0, errors

    @staticmethod
    def validate_projected(data: Dict[str, Any], config: Dict[str, Any]) -> Tuple[bool, List[str]]:
        errors = []
        if not isinstance(data, dict):
            return False, ["Projected output must be a JSON dictionary."]
            
        for f_spec in config.get("fields", []):
            path = f_spec.get("path")
            is_req = f_spec.get("required", False)
            if is_req and (path not in data or data[path] is None):
                errors.append(f"Projected payload missing required path '{path}'.")
                
        return len(errors) == 0, errors
