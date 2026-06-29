"""
Phone number normalization module (E.164 standard).
"""

import re
from typing import Optional

def normalize_phone(phone_str: Optional[str], default_country_code: str = "+1") -> Optional[str]:
    """
    Normalizes a raw phone string into E.164 format.
    Example: '(415) 555-2671' -> '+14155552671'
             '+44 20 7946 0958' -> '+442079460958'
    """
    if not phone_str or not isinstance(phone_str, str):
        return None
    
    cleaned = phone_str.strip()
    if not cleaned:
        return None
        
    has_plus = cleaned.startswith("+")
    # Extract digits
    digits = re.sub(r"\D", "", cleaned)
    
    if not digits:
        return None
        
    if has_plus:
        return f"+{digits}"
    
    # Heuristic for US/North America 10-digit numbers
    if len(digits) == 10:
        return f"{default_country_code}{digits}"
    elif len(digits) == 11 and digits.startswith("1"):
        return f"+{digits}"
    elif len(digits) >= 7:
        # Fallback to appending default country code if missing
        prefix = default_country_code.strip("+")
        return f"+{prefix}{digits}"
        
    return None
