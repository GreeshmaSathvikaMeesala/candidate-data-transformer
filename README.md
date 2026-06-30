# Eightfold Multi-Source Candidate Data Transformer

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/)
[![Tests](https://img.shields.io/badge/tests-8%20passed-success.svg)](./tests)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

An industrial-grade, deterministic **Multi-Source Candidate Data Transformer** built for Eightfold's engineering assignment (Jul-Dec 2026). The system ingests structured and unstructured candidate information across conflicting sources, normalizes field formats, resolves candidate entities, tracks field-level provenance, computes overall confidence scores, and executes runtime projection schemas without code changes.

---

## 🌟 Key Capabilities

1. **Multi-Source Ingestion & Parsing**:
   - **Structured Sources**: Recruiter CSV exports, semi-structured ATS JSON blobs (with unmapped key aliases).
   - **Unstructured Sources**: GitHub profile REST API JSON, Resume prose text/PDF extractions, Recruiter notes (.txt).
2. **Deterministic Normalization**:
   - **Phones**: E.164 standard formatting (`+14155552671`).
   - **Dates**: Uniform `YYYY-MM` formatting across text months, ISO strings, and `Present`.
   - **Country**: ISO-3166 alpha-2 uppercase country code mapping (`US`, `IN`, `GB`).
   - **Skills**: Canonical taxonomy dictionary mapping synonyms (e.g. `ReactJS` &rarr; `React`, `py` &rarr; `Python`).
3. **Entity Resolution & Conflict Merger**:
   - Deduplicates candidates across sources via match keys (email, phone, github handle).
   - Resolves field conflicts using source authority hierarchy (*ATS/Resume > CSV > GitHub > Notes*).
   - Records full provenance logs (`{ field, source, method }`).
   - Calculates mathematical record confidence: `Confidence = 0.6 * AvgSourceQuality + 0.4 * Completeness`.
4. **Configurable Runtime Projection Engine**:
   - Dynamic schema reshaping via JSON configuration (`fields`, `from` path evaluation, per-field normalization, missing directives `null`/`omit`/`error`).
5. **Dual User Surface**:
   - Sleek **CLI Tool** with colored status feedback and JSON streaming.
   - Interactive **Web Visualizer** (`web_dashboard.html`) for visually inspecting canonical profiles, provenance logs, and live projection toggles.

---

## 📁 Project Structure

```
candidate-data-transformer/
├── src/
│   ├── models.py                # Core dataclasses (CanonicalCandidate, Skill, Provenance)
│   ├── merger.py                # Entity resolution, conflict merger, & confidence math
│   ├── projection.py            # Runtime projection engine (JSONPath evaluation)
│   ├── validator.py             # Schema validation engine
│   ├── cli.py                   # Command-line interface tool
│   ├── web_visualizer.py        # Web visualizer HTML dashboard generator
│   ├── normalizers/             # Field normalizers (phone, date, country, skills)
│   └── parsers/                 # Source parsers (CSV, ATS, GitHub, Resume, Notes)
├── data/
│   ├── samples/                 # Raw input samples (CSV, ATS JSON, GitHub, Resume, Notes)
│   ├── configs/                 # Projection configs (default_config.json, custom_projection.json)
│   ├── output_canonical.json    # Transformed canonical profile output
│   ├── output_projected.json    # Transformed projected custom profile output
│   ├── web_dashboard.html       # Generated interactive HTML visualizer
│   └── web_playground.html      # Real-time interactive playground UI
├── scripts/
│   ├── generate_design_doc.py   # PDF Design Document generator
│   └── generate_web_view.py    # Web dashboard runner
├── tests/
│   └── test_transformer.py      # Automated unit & integration test suite
├── AlexChen_alexchen_Eightfold.pdf  # Mandatory 1-page Design Document PDF
└── README.md
```

---

## 🚀 Quick Start & Execution Guide

### Prerequisites
- Python 3.10+ installed on your system.

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Run Automated Test Suite
```bash
python -m unittest discover -s tests -p "test_*.py"
```

### 3. Run Pipeline End-to-End (Default Canonical Schema)
To process all sample input files and output the canonical JSON profile:
```bash
python src/cli.py --input ./data/samples --output ./data/output_canonical.json
```

### 4. Run Pipeline with Custom Runtime Projection Config
To apply the runtime projection config (reshaping output schema, remapping fields, and applying per-field normalization):
```bash
python src/cli.py --input ./data/samples --config ./data/configs/custom_projection.json --output ./data/output_projected.json
```

### 5. Launch Interactive Web Dashboard & Playground
- **Static Dashboard**: Open [web_dashboard.html](file:///C:/Users/greeshma/.gemini/antigravity/scratch/candidate-data-transformer/data/web_dashboard.html) in your browser to inspect current canonical profiles and metadata.
- **Interactive Playground**: Open [web_playground.html](file:///C:/Users/greeshma/.gemini/antigravity/scratch/candidate-data-transformer/data/web_playground.html) in your browser. Paste custom resumes, CSVs, or notes, select source types, and watch the system resolve entities, normalize fields, track provenance, and project JSON in real-time!

### 6. Regenerate Technical Design Document PDF
```bash
python scripts/generate_design_doc.py
```

---

## 🛠 Design Decisions & Edge Cases Handled

### 1. Wrong-but-Confident Protection
Downstream hiring tools depend on accurate data. In our pipeline, unverified or single-source uncorroborated claims are assigned lower field confidence scores. Missing data degrades gracefully to `null` rather than inventing false values.

### 2. CSV Formatting Robustness
Handled unquoted commas inside location fields (e.g. `San Francisco, USA`) by enforcing quote wrapping and multi-delimiters detection during parsing.

### 3. Chronological Experience Merging
Job histories from ATS blobs and Resume texts are unified into a cohesive, non-duplicative timeline with standardized `YYYY-MM` start and end dates.

---

## 🎥 2-Minute Demo Video Guide (Screen Recording Script)

When recording your 2-minute submission video, follow this structured walkthrough:
1. **0:00 - 0:30 (Introduction & CLI Run)**: Show terminal, run `python src/cli.py --input ./data/samples --output ./data/output_canonical.json`. Highlight canonical JSON output and confidence score.
2. **0:30 - 1:10 (Runtime Projection Demo)**: Run `python src/cli.py --input ./data/samples --config ./data/configs/custom_projection.json`. Point out field remapping (`primary_email` from `emails[0]`) and E.164 phone normalization.
3. **1:10 - 1:40 (Web Visualizer & Provenance)**: Open `data/web_dashboard.html`. Show the skills confidence tags and walk through the field provenance trace table showing exact source attribution.
4. **1:40 - 2:00 (Design & Edge Case Discussion)**: Briefly explain your conflict resolution hierarchy (*ATS > CSV > GitHub > Notes*) and how you handled unquoted CSV location fields.
