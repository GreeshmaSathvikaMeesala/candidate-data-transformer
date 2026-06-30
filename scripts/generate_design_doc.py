"""
Script to generate the mandatory 1-page Technical Design Document PDF for Eightfold.
Output file name format: <YourFullName>_<YourEmail>_Eightfold.pdf
"""

import os
import sys

from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

def main():
    if sys.stdout.encoding.lower() != 'utf-8':
        try:
            sys.stdout.reconfigure(encoding='utf-8')
        except Exception:
            pass

    pdf_filename = "GreeshmaSathvika_mgs.2005_Eightfold.pdf"
    output_path = os.path.abspath(pdf_filename)

    doc = SimpleDocTemplate(
        output_path,
        pagesize=letter,
        rightMargin=36,
        leftMargin=36,
        topMargin=36,
        bottomMargin=36
    )

    styles = getSampleStyleSheet()
    
    # Custom Palette
    c_primary = colors.HexColor("#1e3a8a")
    c_secondary = colors.HexColor("#0284c7")
    c_dark = colors.HexColor("#0f172a")
    c_bg = colors.HexColor("#f8fafc")

    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=18,
        leading=22,
        textColor=c_primary,
        alignment=0,
        spaceAfter=2
    )

    subtitle_style = ParagraphStyle(
        'DocSubtitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=10,
        leading=14,
        textColor=c_secondary,
        alignment=0,
        spaceAfter=8
    )

    h2_style = ParagraphStyle(
        'SectionH2',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=11,
        leading=14,
        textColor=c_primary,
        spaceBefore=6,
        spaceAfter=4
    )

    body_style = ParagraphStyle(
        'BodyDark',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8.5,
        leading=11.5,
        textColor=c_dark,
        spaceAfter=4
    )

    bullet_style = ParagraphStyle(
        'BulletText',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8.5,
        leading=11,
        textColor=c_dark,
        leftIndent=10,
        spaceAfter=2
    )

    story = []

    # Title Banner
    story.append(Paragraph("Eightfold Engineering Assignment — System Design", title_style))
    story.append(Paragraph("Multi-Source Candidate Data Transformer | Stage 1 Technical Architecture", subtitle_style))
    story.append(HRFlowable(width="100%", thickness=1.5, color=c_primary, spaceAfter=8))

    # Section 1: Pipeline Breakdown
    story.append(Paragraph("1. Decoupled Pipeline Breakdown", h2_style))
    pipeline_text = "The architecture executes in a deterministic 7-stage pipeline: <b>Detect</b> (identifies file types) &rarr; <b>Extract</b> (standardizes raw payloads) &rarr; <b>Normalize</b> (formats phone/date/country/skills) &rarr; <b>Merge</b> (entity deduplication & conflict resolution) &rarr; <b>Confidence</b> (provenance & scoring) &rarr; <b>Project</b> (runtime config schema reshaping) &rarr; <b>Validate</b>."
    story.append(Paragraph(pipeline_text, body_style))

    # Section 2: Canonical Schema & Normalization
    story.append(Paragraph("2. Canonical Output Schema & Normalization Standards", h2_style))
    schema_data = [
        [Paragraph("<b>Field Category</b>", body_style), Paragraph("<b>Target Standard / Shape</b>", body_style), Paragraph("<b>Normalization Logic & Fallback</b>", body_style)],
        [Paragraph("Phone Numbers", body_style), Paragraph("E.164 (e.g. +14155552671)", body_style), Paragraph("Strips non-digits; prepends country code heuristics if missing.", body_style)],
        [Paragraph("Dates / History", body_style), Paragraph("YYYY-MM / 'Present'", body_style), Paragraph("Parses text months, ISO dates, & year-only into uniform YYYY-MM.", body_style)],
        [Paragraph("Country Code", body_style), Paragraph("ISO-3166 alpha-2 (e.g. US, IN)", body_style), Paragraph("Dictionary lookup mapping country names & aliases to 2-letter code.", body_style)],
        [Paragraph("Skills Taxonomy", body_style), Paragraph("[ { name, confidence, sources } ]", body_style), Paragraph("Canonical taxonomy mapping (e.g. ReactJS &rarr; React, py &rarr; Python).", body_style)]
    ]
    t = Table(schema_data, colWidths=[110, 150, 280])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#e2e8f0")),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#cbd5e1")),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
    ]))
    story.append(t)

    # Section 3: Merge Policy & Confidence Scoring
    story.append(Paragraph("3. Merge Policy, Conflict Resolution & Confidence Math", h2_style))
    story.append(Paragraph("<b>Entity Resolution (Match Keys):</b> Candidate records across structured (CSV, ATS) and unstructured (GitHub, Resume, Notes) sources are clustered into unified entities by matching primary email, E.164 phone, or GitHub handle.", bullet_style))
    story.append(Paragraph("<b>Conflict Winner Selection:</b> Field conflicts are resolved via source authority hierarchy: <i>ATS JSON / Resume (0.95) &gt; Recruiter CSV (0.85) &gt; GitHub API (0.80) &gt; Recruiter Notes (0.70)</i>.", bullet_style))
    story.append(Paragraph("<b>Provenance & Confidence:</b> Every resolved field records a <code>ProvenanceRecord</code> with exact source and method (e.g., <code>highest_authority_win</code>, <code>merged_unique_set</code>). Overall record confidence is calculated mathematically as: <i>Confidence = 0.6 &times; (Avg Source Quality) + 0.4 &times; (Schema Completeness)</i>.", bullet_style))

    # Section 4: Configurable Runtime Projection Engine
    story.append(Paragraph("4. Configurable Runtime Projection Engine", h2_style))
    proj_text = "To allow downstream consumers to customize output shapes without code changes, a isolated <b>Projection Engine</b> executes at runtime. It evaluates path expressions (e.g., <code>emails[0]</code>, <code>skills[].name</code>), field remapping (<code>from</code>), per-field formatting, and missing value directives (<code>null</code>, <code>omit</code>, or <code>error</code>)."
    story.append(Paragraph(proj_text, body_style))

    # Section 5: Edge Cases Handled & Trade-offs
    story.append(Paragraph("5. Handled Edge Cases & Scope Trade-offs", h2_style))
    story.append(Paragraph("• <b>Handled Edge Cases:</b> (1) Unquoted CSV commas in location strings separated gracefully; (2) Contradictory date formats normalized safely without crashing; (3) Missing or corrupt JSON fields degraded to <code>null</code> without inventing false data; (4) Duplicate skills across sources merged into single canonical entries with boosted confidence.", bullet_style))
    story.append(Paragraph("• <b>Scope Trade-offs Under Time Pressure:</b> Focused heavily on engine correctness, strict deterministic merging, unit tests, and runtime projections. Heavy deep-learning NLP parser models for unstructured resumes were intentionally deferred in favor of fast, deterministic regex heuristic extractions to guarantee scale over thousands of candidates.", bullet_style))

    doc.build(story)
    print(f"✅ Generated mandatory 1-page Design Document PDF at '{output_path}'.")

if __name__ == "__main__":
    main()
