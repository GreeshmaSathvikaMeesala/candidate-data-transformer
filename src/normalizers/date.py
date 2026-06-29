"""
Date normalization module converting dates to YYYY-MM format.
"""

import re
from datetime import datetime
from typing import Optional

MONTH_MAP = {
    "jan": "01", "january": "01",
    "feb": "02", "february": "02",
    "mar": "03", "march": "03",
    "apr": "04", "april": "04",
    "may": "05",
    "jun": "06", "june": "06",
    "jul": "07", "july": "07",
    "aug": "08", "august": "08",
    "sep": "09", "september": "09",
    "oct": "10", "october": "10",
    "nov": "11", "november": "11",
    "dec": "12", "december": "12"
}

def normalize_date(date_str: Optional[str]) -> Optional[str]:
    """
    Normalizes diverse date formats into YYYY-MM standard.
    Examples:
      'Jan 2020' -> '2020-01'
      '2020/05/15' -> '2020-05'
      'Present' -> 'Present'
      '2018' -> '2018-01'
    """
    if not date_str or not isinstance(date_str, str):
        return None
        
    cleaned = date_str.strip().lower()
    if not cleaned:
        return None
        
    if cleaned in ["present", "current", "now", "ongoing"]:
        return "Present"
        
    # Check for YYYY-MM or YYYY/MM or YYYY-MM-DD
    iso_match = re.match(r"^(\d{4})[-/.](\d{1,2})(?:[-/.].*)?$", cleaned)
    if iso_match:
        year, month = iso_match.group(1), iso_match.group(2).zfill(2)
        return f"{year}-{month}"
        
    # Check for Month Year (e.g., "Jan 2020", "January 2020", "01/2020")
    month_year_match = re.match(r"^([a-z]+|\d{1,2})[-/,\s]+(\d{4})$", cleaned)
    if month_year_match:
        m_part, year = month_year_match.group(1), month_year_match.group(2)
        if m_part.isdigit():
            month = m_part.zfill(2)
        else:
            month = MONTH_MAP.get(m_part, "01")
        return f"{year}-{month}"
        
    # Check for Year Month (e.g. "2020 Jan")
    year_month_match = re.match(r"^(\d{4})[-/,\s]+([a-z]+)$", cleaned)
    if year_month_match:
        year, m_part = year_month_match.group(1), year_month_match.group(2)
        month = MONTH_MAP.get(m_part, "01")
        return f"{year}-{month}"
        
    # Just year (e.g. "2020")
    year_match = re.match(r"^(\d{4})$", cleaned)
    if year_match:
        return f"{year_match.group(1)}-01"
        
    return None
