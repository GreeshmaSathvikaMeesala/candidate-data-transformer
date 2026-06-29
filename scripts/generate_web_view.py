"""
Script to generate the interactive web visualization dashboard HTML file.
"""

import os
import sys
import json

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.web_visualizer import generate_web_dashboard

def main():
    if sys.stdout.encoding.lower() != 'utf-8':
        try:
            sys.stdout.reconfigure(encoding='utf-8')
        except Exception:
            pass
    canonical_path = os.path.abspath("./data/output_canonical.json")
    projected_path = os.path.abspath("./data/output_projected.json")
    out_html = os.path.abspath("./data/web_dashboard.html")

    with open(canonical_path, "r", encoding="utf-8") as f:
        canonical_dict = json.load(f)
    with open(projected_path, "r", encoding="utf-8") as f:
        projected_dict = json.load(f)

    generate_web_dashboard(canonical_dict, projected_dict, out_html)
    print(f"✅ Generated Web Visualizer Dashboard at '{out_html}'.")

if __name__ == "__main__":
    main()
