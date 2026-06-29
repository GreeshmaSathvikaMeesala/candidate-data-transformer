"""
Configurable Runtime Projection Engine.
Evaluates custom schema mappings, path extractions, remapping, normalization, and missing value rules.
"""

import re
from typing import Dict, Any, List, Optional
from src.models import CanonicalCandidate
from src.normalizers.phone import normalize_phone
from src.normalizers.skills import normalize_skill

def evaluate_path(data: Dict[str, Any], path: str) -> Any:
    """
    Evaluates path expressions like 'full_name', 'emails[0]', 'skills[].name', 'location.country'.
    """
    if not path or not data:
        return None
        
    # Handle array extraction like 'skills[].name'
    if "[]. " in path or path.endswith("[]") or "[]." in path:
        parts = path.split("[].")
        array_key = parts[0].replace("[]", "")
        arr = data.get(array_key, [])
        if not isinstance(arr, list):
            return []
        if len(parts) == 1:
            return arr
        sub_path = parts[1]
        return [evaluate_path(item, sub_path) if isinstance(item, dict) else item for item in arr]
        
    # Handle direct array indexing like 'emails[0]'
    array_index_match = re.match(r"^([a-zA-Z0-9_]+)\[(\d+)\]$", path)
    if array_index_match:
        arr_key, idx = array_index_match.group(1), int(array_index_match.group(2))
        arr = data.get(arr_key, [])
        if isinstance(arr, list) and 0 <= idx < len(arr):
            return arr[idx]
        return None
        
    # Handle nested object path like 'location.country'
    if "." in path:
        parts = path.split(".")
        val = data
        for p in parts:
            if isinstance(val, dict):
                val = val.get(p)
            else:
                return None
        return val
        
    return data.get(path)

class ProjectionEngine:
    """
    Applies runtime configuration to project a CanonicalCandidate into a target schema structure.
    """
    
    def project(self, candidate: CanonicalCandidate, config: Dict[str, Any]) -> Dict[str, Any]:
        canonical_dict = candidate.to_dict()
        output: Dict[str, Any] = {}
        
        on_missing_global = config.get("on_missing", "null")
        fields_config = config.get("fields", [])
        
        for f_spec in fields_config:
            target_path = f_spec.get("path")
            source_path = f_spec.get("from", target_path)
            is_required = f_spec.get("required", False)
            norm_rule = f_spec.get("normalize")
            field_on_missing = f_spec.get("on_missing", on_missing_global)
            
            val = evaluate_path(canonical_dict, source_path)
            
            # Apply per-field normalization if requested
            if val is not None:
                if norm_rule == "E164":
                    if isinstance(val, list):
                        val = [normalize_phone(str(p)) for p in val if p]
                    else:
                        val = normalize_phone(str(val))
                elif norm_rule == "canonical":
                    if isinstance(val, list):
                        val = [normalize_skill(str(s)) for s in val if s]
                    else:
                        val = normalize_skill(str(val))
                        
            # Handle missing / null value rules
            if val is None or (isinstance(val, list) and len(val) == 0):
                if is_required or field_on_missing == "error":
                    raise ValueError(f"Required projected field '{target_path}' (from '{source_path}') is missing or empty.")
                elif field_on_missing == "omit":
                    continue
                elif field_on_missing == "null":
                    val = None
                    
            output[target_path] = val
            
        # Optional metadata toggles
        if config.get("include_confidence", False):
            output["overall_confidence"] = canonical_dict.get("overall_confidence", 1.0)
            
        if config.get("include_provenance", False):
            output["provenance"] = canonical_dict.get("provenance", [])
            
        return output
