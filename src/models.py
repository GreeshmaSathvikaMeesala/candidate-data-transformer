"""
Data models and type definitions for the Multi-Source Candidate Data Transformer.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional

@dataclass
class Location:
    city: Optional[str] = None
    region: Optional[str] = None
    country: Optional[str] = None  # ISO-3166 alpha-2

    def to_dict(self) -> Dict[str, Any]:
        return {
            "city": self.city,
            "region": self.region,
            "country": self.country
        }

@dataclass
class Links:
    linkedin: Optional[str] = None
    github: Optional[str] = None
    portfolio: Optional[str] = None
    other: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "linkedin": self.linkedin,
            "github": self.github,
            "portfolio": self.portfolio,
            "other": self.other
        }

@dataclass
class SkillItem:
    name: str
    confidence: float
    sources: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "confidence": round(self.confidence, 2),
            "sources": self.sources
        }

@dataclass
class ExperienceItem:
    company: str
    title: str
    start: Optional[str] = None  # YYYY-MM
    end: Optional[str] = None    # YYYY-MM or 'Present'
    summary: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "company": self.company,
            "title": self.title,
            "start": self.start,
            "end": self.end,
            "summary": self.summary
        }

@dataclass
class EducationItem:
    institution: str
    degree: Optional[str] = None
    field: Optional[str] = None
    end_year: Optional[int] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "institution": self.institution,
            "degree": self.degree,
            "field": self.field,
            "end_year": self.end_year
        }

@dataclass
class ProvenanceRecord:
    field: str
    source: str
    method: str

    def to_dict(self) -> Dict[str, Any]:
        return {
            "field": self.field,
            "source": self.source,
            "method": self.method
        }

@dataclass
class CanonicalCandidate:
    candidate_id: str
    full_name: str
    emails: List[str] = field(default_factory=list)
    phones: List[str] = field(default_factory=list)
    location: Location = field(default_factory=Location)
    links: Links = field(default_factory=Links)
    headline: Optional[str] = None
    years_experience: Optional[float] = None
    skills: List[SkillItem] = field(default_factory=list)
    experience: List[ExperienceItem] = field(default_factory=list)
    education: List[EducationItem] = field(default_factory=list)
    provenance: List[ProvenanceRecord] = field(default_factory=list)
    overall_confidence: float = 1.0

    def to_dict(self) -> Dict[str, Any]:
        return {
            "candidate_id": self.candidate_id,
            "full_name": self.full_name,
            "emails": self.emails,
            "phones": self.phones,
            "location": self.location.to_dict(),
            "links": self.links.to_dict(),
            "headline": self.headline,
            "years_experience": self.years_experience,
            "skills": [s.to_dict() for s in self.skills],
            "experience": [e.to_dict() for e in self.experience],
            "education": [ed.to_dict() for ed in self.education],
            "provenance": [p.to_dict() for p in self.provenance],
            "overall_confidence": round(self.overall_confidence, 2)
        }

@dataclass
class RawSourceRecord:
    source_name: str
    source_type: str  # 'structured' or 'unstructured'
    raw_data: Dict[str, Any]
    extracted_fields: Dict[str, Any] = field(default_factory=dict)
