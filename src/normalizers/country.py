"""
Country normalization module mapping country names to ISO-3166 alpha-2 standard.
"""

from typing import Optional

COUNTRY_MAPPING = {
    "us": "US", "usa": "US", "united states": "US", "united states of america": "US",
    "in": "IN", "india": "IN",
    "uk": "GB", "gb": "GB", "united kingdom": "GB", "great britain": "GB",
    "ca": "CA", "canada": "CA",
    "de": "DE", "germany": "DE", "deutschland": "DE",
    "fr": "FR", "france": "FR",
    "au": "AU", "australia": "AU", "aus": "AU",
    "jp": "JP", "japan": "JP",
    "sg": "SG", "singapore": "SG"
}

def normalize_country(country_str: Optional[str]) -> Optional[str]:
    """
    Normalizes raw country names into ISO-3166 alpha-2 uppercase code.
    Example: 'United States' -> 'US', 'USA' -> 'US'
    """
    if not country_str or not isinstance(country_str, str):
        return None
        
    cleaned = country_str.strip().lower()
    if not cleaned:
        return None
        
    return COUNTRY_MAPPING.get(cleaned, cleaned.upper() if len(cleaned) == 2 else None)
