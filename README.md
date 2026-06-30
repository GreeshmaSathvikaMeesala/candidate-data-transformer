# Eightfold Multi-Source Candidate Data Transformer

> Industrial-grade deterministic candidate data transformation pipeline built for the Eightfold Software Engineering Assignment (Jul–Dec 2026).

---

## Overview

The **Multi-Source Candidate Data Transformer** ingests structured and unstructured candidate information from multiple systems, resolves conflicting records into a single canonical candidate profile, tracks complete field-level provenance, computes confidence scores, and generates configurable output schemas without modifying application code.

The system is fully deterministic, extensively tested, and designed around modular engineering principles.

---

## Features

### Multi-Source Data Ingestion

Supports candidate information from multiple formats:

- Recruiter CSV exports
- ATS JSON records
- GitHub Profile API JSON
- Resume text/PDF extraction
- Recruiter Notes (.txt)

---

### Deterministic Data Normalization

Automatically standardizes:

| Field | Output Format |
|--------|---------------|
| Phone Numbers | E.164 (+14155552671) |
| Dates | YYYY-MM |
| Countries | ISO-3166 Alpha-2 |
| Skills | Canonical Taxonomy |

Example:

```
ReactJS
React.js
react

↓

React
```

---

### Entity Resolution

Duplicate candidates are detected using

- Email
- Phone Number
- GitHub Username

Records are merged into one canonical profile.

---

### Conflict Resolution

When conflicting values exist, source priority is applied:

```
ATS / Resume
        ↓
Recruiter CSV
        ↓
GitHub API
        ↓
Recruiter Notes
```

Every selected value stores complete provenance metadata.

Example:

```json
{
  "field": "phone",
  "source": "ATS",
  "method": "Highest Authority"
}
```

---

### Confidence Scoring

Each canonical profile receives a deterministic confidence score.

Formula:

```
Confidence =
0.6 × Average Source Quality
+
0.4 × Completeness
```

---

### Runtime Projection Engine

Output schemas are completely configurable using JSON.

No code changes are required.

Example:

```json
{
    "primary_email": "emails[0]",
    "skills": "skills[*].name",
    "country": "location.country"
}
```

---

### Validation Engine

Projection schemas are validated before execution.

Supports:

- required fields
- type checking
- missing value handling
- invalid path detection

---

### Interactive Dashboard

Includes a lightweight HTML dashboard for visual inspection.

Features:

- Canonical Profile Viewer
- Provenance Explorer
- Confidence Display
- Runtime Projection Preview

---

## Project Structure

```
candidate-data-transformer/

├── src/
│   ├── cli.py
│   ├── merger.py
│   ├── projection.py
│   ├── validator.py
│   ├── models.py
│   ├── web_visualizer.py
│   ├── normalizers/
│   └── parsers/
│
├── data/
│   ├── samples/
│   ├── configs/
│   ├── output_canonical.json
│   ├── output_projected.json
│   ├── web_dashboard.html
│   └── web_playground.html
│
├── scripts/
│   ├── generate_design_doc.py
│   └── generate_web_view.py
│
├── tests/
│   └── test_transformer.py
│
├── requirements.txt
├── README.md
└── AlexChen_alexchen_Eightfold.pdf
```

---

# Installation

Clone the repository

```bash
git clone <repository-url>
cd candidate-data-transformer
```

Install dependencies

```bash
pip install -r requirements.txt
```

---

# Running Tests

Execute the complete automated test suite.

```bash
python -m unittest discover -s tests -p "test_*.py"
```

---

# Running the Pipeline

## Canonical Profile

```bash
python src/cli.py \
--input ./data/samples \
--output ./data/output_canonical.json
```

---

## Runtime Projection

```bash
python src/cli.py \
--input ./data/samples \
--config ./data/configs/custom_projection.json \
--output ./data/output_projected.json
```

---

# Web Dashboard

Generate the dashboard

```bash
python scripts/generate_web_view.py
```

Open

```
data/web_dashboard.html
```

---

# Generate Design Document

```bash
python scripts/generate_design_doc.py
```

---

# Sample Output

Canonical Candidate

```json
{
  "name": "Alex Chen",
  "email": "alex@example.com",
  "phone": "+14155552671",
  "country": "US",
  "skills": [
    "Python",
    "React",
    "AWS"
  ],
  "confidence": 0.93
}
```

---

# Engineering Highlights

- Deterministic processing
- Modular architecture
- Runtime configurable projection engine
- Field-level provenance tracking
- Source authority conflict resolution
- Automated testing
- Interactive visualization
- Extensible parser framework

---

# Edge Cases Handled

✔ Duplicate candidates across sources

✔ Conflicting field values

✔ Missing information

✔ Unquoted CSV commas

✔ Resume date parsing

✔ Skill synonym mapping

✔ Country normalization

✔ Invalid projection schemas

✔ Partial candidate records

---

# Technologies

- Python 3.10+
- Dataclasses
- JSON
- CSV
- HTML
- JavaScript
- unittest

---

# Assignment Deliverables

- Source Code
- Sample Input Data
- Canonical Output
- Runtime Projection Output
- Automated Tests
- Interactive Dashboard
- Design Document PDF
- README
- 2-Minute Demonstration Video

---

# License

This repository was developed solely for the Eightfold Engineering Assignment (2026).
