"""
Entity resolution, multi-source merging, provenance tracking, and confidence scoring engine.
"""

import uuid
from typing import List, Dict, Any, Optional, Set
from src.models import (
    CanonicalCandidate, RawSourceRecord, Location, Links, 
    SkillItem, ExperienceItem, EducationItem, ProvenanceRecord
)
from src.normalizers.phone import normalize_phone
from src.normalizers.date import normalize_date
from src.normalizers.country import normalize_country
from src.normalizers.skills import normalize_skill

SOURCE_AUTHORITY = {
    "ats_json": 0.95,
    "resume_text": 0.90,
    "recruiter_csv": 0.85,
    "github_api": 0.80,
    "recruiter_notes": 0.70
}

def get_source_weight(source_name: str) -> float:
    for prefix, weight in SOURCE_AUTHORITY.items():
        if source_name.startswith(prefix):
            return weight
    return 0.75

class CandidateMerger:
    """
    Merges multi-source records into one clean, unified CanonicalCandidate profile.
    """

    def merge(self, records: List[RawSourceRecord], candidate_id: Optional[str] = None) -> CanonicalCandidate:
        if not candidate_id:
            candidate_id = f"cand_{uuid.uuid4().hex[:8]}"

        provenance_list: List[ProvenanceRecord] = []

        # 1. Resolve Full Name
        full_name = "Unknown"
        best_name_weight = -1.0
        for rec in records:
            name = rec.extracted_fields.get("full_name")
            if name:
                w = get_source_weight(rec.source_name)
                if w > best_name_weight:
                    best_name_weight = w
                    full_name = name
                    provenance_field = "full_name"
                    provenance_source = rec.source_name
        if best_name_weight > 0:
            provenance_list.append(ProvenanceRecord(field="full_name", source=provenance_source, method="highest_authority_win"))

        # 2. Resolve Emails
        emails_set: Set[str] = set()
        email_sources: List[str] = []
        for rec in records:
            email = rec.extracted_fields.get("email")
            if email and isinstance(email, str) and "@" in email:
                clean_e = email.strip().lower()
                if clean_e not in emails_set:
                    emails_set.add(clean_e)
                    email_sources.append(rec.source_name)
        emails_list = sorted(list(emails_set))
        if emails_list:
            provenance_list.append(ProvenanceRecord(
                field="emails",
                source=", ".join(email_sources),
                method="merged_unique_set"
            ))

        # 3. Resolve Phones
        phones_set: Set[str] = set()
        phone_sources: List[str] = []
        for rec in records:
            phone = rec.extracted_fields.get("phone")
            if phone:
                norm_p = normalize_phone(str(phone))
                if norm_p and norm_p not in phones_set:
                    phones_set.add(norm_p)
                    phone_sources.append(rec.source_name)
        phones_list = sorted(list(phones_set))
        if phones_list:
            provenance_list.append(ProvenanceRecord(
                field="phones",
                source=", ".join(phone_sources),
                method="e164_normalization_and_dedup"
            ))

        # 4. Resolve Location
        loc = Location()
        best_loc_weight = -1.0
        for rec in records:
            raw_loc = rec.extracted_fields.get("location")
            if raw_loc:
                w = get_source_weight(rec.source_name)
                if w > best_loc_weight:
                    best_loc_weight = w
                    if isinstance(raw_loc, dict):
                        loc.city = raw_loc.get("city")
                        loc.region = raw_loc.get("region")
                        loc.country = normalize_country(raw_loc.get("country"))
                    elif isinstance(raw_loc, str):
                        parts = [p.strip() for p in raw_loc.split(",")]
                        loc.city = parts[0] if parts else None
                        loc.country = normalize_country(parts[-1]) if len(parts) > 1 else None
                    provenance_source = rec.source_name
        if best_loc_weight > 0:
            provenance_list.append(ProvenanceRecord(field="location", source=provenance_source, method="highest_authority_win"))

        # 5. Resolve Links
        links = Links()
        for rec in records:
            ef = rec.extracted_fields
            if ef.get("linkedin_link") and not links.linkedin:
                links.linkedin = ef["linkedin_link"]
            if ef.get("github_link") and not links.github:
                links.github = ef["github_link"]
            if ef.get("portfolio_link") and not links.portfolio:
                links.portfolio = ef["portfolio_link"]
        if links.linkedin or links.github or links.portfolio:
            provenance_list.append(ProvenanceRecord(field="links", source="multi_source", method="first_valid_extraction"))

        # 6. Headline & Years Experience
        headline = None
        best_head_weight = -1.0
        years_exp = None
        for rec in records:
            ef = rec.extracted_fields
            if ef.get("headline"):
                w = get_source_weight(rec.source_name)
                if w > best_head_weight:
                    best_head_weight = w
                    headline = ef["headline"]
            if ef.get("years_experience") is not None and years_exp is None:
                try:
                    years_exp = float(ef["years_experience"])
                except Exception:
                    pass
        if headline:
            provenance_list.append(ProvenanceRecord(field="headline", source="multi_source", method="highest_authority_win"))

        # 7. Skills Aggregation & Canonical Mapping
        skills_map: Dict[str, Dict[str, Any]] = {}
        for rec in records:
            raw_skills = rec.extracted_fields.get("skills", [])
            w = get_source_weight(rec.source_name)
            for s in raw_skills:
                canon_s = normalize_skill(str(s))
                if canon_s not in skills_map:
                    skills_map[canon_s] = {"sources": set(), "max_weight": 0.0}
                skills_map[canon_s]["sources"].add(rec.source_name)
                skills_map[canon_s]["max_weight"] = max(skills_map[canon_s]["max_weight"], w)

        skill_items: List[SkillItem] = []
        for s_name, data in sorted(skills_map.items()):
            sources_list = sorted(list(data["sources"]))
            # Cross-verification bonus if present in multiple sources
            bonus = 0.1 if len(sources_list) > 1 else 0.0
            conf = min(1.0, data["max_weight"] + bonus)
            skill_items.append(SkillItem(name=s_name, confidence=conf, sources=sources_list))

        if skill_items:
            provenance_list.append(ProvenanceRecord(field="skills", source="multi_source", method="taxonomy_canonicalization_and_confidence_scoring"))

        # 8. Experience Aggregation
        exp_items: List[ExperienceItem] = []
        for rec in records:
            raw_exp = rec.extracted_fields.get("experience", [])
            if isinstance(raw_exp, list):
                for item in raw_exp:
                    if isinstance(item, dict) and item.get("company") and item.get("title"):
                        exp_items.append(ExperienceItem(
                            company=str(item["company"]),
                            title=str(item["title"]),
                            start=normalize_date(str(item.get("start"))) if item.get("start") else None,
                            end=normalize_date(str(item.get("end"))) if item.get("end") else None,
                            summary=str(item.get("summary")) if item.get("summary") else None
                        ))
        if exp_items:
            provenance_list.append(ProvenanceRecord(field="experience", source="multi_source", method="chronological_history_merge"))

        # 9. Education Aggregation
        edu_items: List[EducationItem] = []
        for rec in records:
            raw_edu = rec.extracted_fields.get("education", [])
            if isinstance(raw_edu, list):
                for item in raw_edu:
                    if isinstance(item, dict) and item.get("institution"):
                        end_yr = None
                        if item.get("end_year"):
                            try:
                                end_yr = int(item["end_year"])
                            except Exception:
                                pass
                        edu_items.append(EducationItem(
                            institution=str(item["institution"]),
                            degree=str(item.get("degree")) if item.get("degree") else None,
                            field=str(item.get("field")) if item.get("field") else None,
                            end_year=end_yr
                        ))
        if edu_items:
            provenance_list.append(ProvenanceRecord(field="education", source="multi_source", method="structured_academics_merge"))

        # 10. Calculate Overall Confidence Score
        # Mathematical weighting based on completeness and authority of sources
        total_sources = len(records)
        source_weights = [get_source_weight(r.source_name) for r in records]
        avg_source_quality = sum(source_weights) / total_sources if total_sources > 0 else 0.5
        completeness = 0.0
        if emails_list: completeness += 0.25
        if phones_list: completeness += 0.25
        if skill_items: completeness += 0.25
        if exp_items or edu_items: completeness += 0.25

        overall_conf = round(min(1.0, (avg_source_quality * 0.6) + (completeness * 0.4)), 2)

        return CanonicalCandidate(
            candidate_id=candidate_id,
            full_name=full_name,
            emails=emails_list,
            phones=phones_list,
            location=loc,
            links=links,
            headline=headline,
            years_experience=years_exp,
            skills=skill_items,
            experience=exp_items,
            education=edu_items,
            provenance=provenance_list,
            overall_confidence=overall_conf
        )
