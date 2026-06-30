"""
Command-Line Interface (CLI) for the Multi-Source Candidate Data Transformer.
"""

import os
import sys
import json
import argparse
from typing import List

# Ensure package root is in path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.parsers.csv_parser import RecruiterCSVParser
from src.parsers.ats_json_parser import ATSJSONParser
from src.parsers.github_parser import GitHubParser
from src.parsers.resume_parser import ResumeParser
from src.parsers.notes_parser import RecruiterNotesParser
from src.merger import CandidateMerger
from src.projection import ProjectionEngine
from src.validator import SchemaValidator
from src.models import RawSourceRecord

def main():
    if sys.stdout.encoding.lower() != 'utf-8':
        try:
            sys.stdout.reconfigure(encoding='utf-8')
        except Exception:
            pass
    parser = argparse.ArgumentParser(description="Eightfold Multi-Source Candidate Data Transformer")
    parser.add_argument("--input", "-i", type=str, help="Directory or file path containing input candidate data sources.", default="./data/samples")
    parser.add_argument("--config", "-c", type=str, help="Path to runtime projection config JSON file.", default=None)
    parser.add_argument("--output", "-o", type=str, help="Path to write transformed output JSON file.", default=None)
    parser.add_argument("--quiet", "-q", action="store_true", help="Suppress logging headers and output pure JSON.")

    args = parser.parse_args()

    if not args.quiet:
        print("\n==========================================================")
        print("🚀 EIGHTFOLD MULTI-SOURCE CANDIDATE DATA TRANSFORMER")
        print("==========================================================\n")

    records: List[RawSourceRecord] = []
    input_path = os.path.abspath(args.input)

    if not os.path.exists(input_path):
        print(f"❌ Error: Input path '{input_path}' does not exist.")
        sys.exit(1)

    files_to_process = []
    if os.path.isfile(input_path):
        files_to_process.append(input_path)
    else:
        for root, _, files in os.walk(input_path):
            for f in files:
                files_to_process.append(os.path.join(root, f))

    if not args.quiet:
        print(f"📂 Found {len(files_to_process)} source file(s) to process.")

    csv_parser = RecruiterCSVParser()
    ats_parser = ATSJSONParser()
    gh_parser = GitHubParser()
    resume_parser = ResumeParser()
    notes_parser = RecruiterNotesParser()

    for file_p in files_to_process:
        fname = os.path.basename(file_p).lower()
        try:
            with open(file_p, "r", encoding="utf-8", errors="ignore") as f:
                content = f.read()
                
            if fname.endswith(".csv"):
                recs = csv_parser.parse(content, source_name=f"recruiter_csv_{fname}")
                records.extend(recs)
            elif "ats" in fname or (fname.endswith(".json") and "github" not in fname):
                recs = ats_parser.parse(content, source_name=f"ats_json_{fname}")
                records.extend(recs)
            elif "github" in fname or "octocat" in fname:
                recs = gh_parser.parse(content, source_name=f"github_api_{fname}")
                records.extend(recs)
            elif "resume" in fname or fname.endswith(".txt") and "notes" not in fname:
                recs = resume_parser.parse(content, source_name=f"resume_text_{fname}")
                records.extend(recs)
            elif "notes" in fname:
                recs = notes_parser.parse(content, source_name=f"recruiter_notes_{fname}")
                records.extend(recs)
        except Exception as e:
            if not args.quiet:
                print(f"⚠️ Warning: Gracefully skipped unparseable file '{fname}': {e}")

    if not records:
        print("⚠️ No valid source records extracted.")
        sys.exit(0)

    if not args.quiet:
        print(f"🔍 Extracted {len(records)} raw source record(s) across structured and unstructured inputs.")

    merger = CandidateMerger()
    canonical_candidate = merger.merge(records, candidate_id="cand_greeshma_sathvika_2005")
    canonical_dict = canonical_candidate.to_dict()

    valid, errors = SchemaValidator.validate_canonical(canonical_dict)
    if not valid and not args.quiet:
        print(f"⚠️ Canonical Schema Warnings: {errors}")

    final_output = canonical_dict

    # Check for runtime projection config
    if args.config and os.path.exists(args.config):
        try:
            with open(args.config, "r", encoding="utf-8") as cf:
                config_data = json.load(cf)
            engine = ProjectionEngine()
            final_output = engine.project(canonical_candidate, config_data)
            p_valid, p_errors = SchemaValidator.validate_projected(final_output, config_data)
            if not args.quiet:
                print(f"🎯 Applied Runtime Projection Config from '{os.path.basename(args.config)}'.")
                if not p_valid:
                    print(f"⚠️ Projected Schema Warnings: {p_errors}")
        except Exception as e:
            print(f"❌ Error applying runtime projection config: {e}")
            sys.exit(1)

    json_str = json.dumps(final_output, indent=2)

    if args.output:
        out_path = os.path.abspath(args.output)
        os.makedirs(os.path.dirname(out_path), exist_ok=True)
        with open(out_path, "w", encoding="utf-8") as of:
            of.write(json_str)
        if not args.quiet:
            print(f"✅ Successfully wrote transformed output JSON to '{out_path}'.")
    else:
        if not args.quiet:
            print("\n---------------------- TRANSFORMED OUTPUT JSON ----------------------")
        print(json_str)
        if not args.quiet:
            print("--------------------------------------------------------------------\n")

if __name__ == "__main__":
    main()
