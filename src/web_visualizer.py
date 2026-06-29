"""
Web visualizer module generating an interactive HTML dashboard for inspecting canonical profiles and runtime projections.
"""

import json
import os
from typing import Dict, Any

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Eightfold Multi-Source Candidate Visualizer</title>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap" rel="stylesheet">
    <style>
        :root {
            --bg-color: #0f172a;
            --card-bg: #1e293b;
            --accent-color: #38bdf8;
            --accent-glow: rgba(56, 189, 248, 0.2);
            --text-main: #f8fafc;
            --text-muted: #94a3b8;
            --border-color: #334155;
            --success-color: #10b981;
            --warning-color: #f59e0b;
        }
        * { box-sizing: border-box; margin: 0; padding: 0; font-family: 'Inter', sans-serif; }
        body { background-color: var(--bg-color); color: var(--text-main); padding: 2rem; }
        header { margin-bottom: 2rem; border-bottom: 1px solid var(--border-color); padding-bottom: 1rem; display: flex; justify-content: space-between; align-items: center; }
        h1 { font-size: 1.75rem; font-weight: 700; color: var(--accent-color); }
        .subtitle { color: var(--text-muted); font-size: 0.9rem; margin-top: 0.25rem; }
        .grid { display: grid; grid-template-columns: 1fr 1fr; gap: 1.5rem; }
        .card { background: var(--card-bg); border: 1px solid var(--border-color); border-radius: 12px; padding: 1.5rem; box-shadow: 0 4px 6px -1px rgba(0,0,0,0.1); }
        .card-header { font-size: 1.1rem; font-weight: 600; margin-bottom: 1rem; color: var(--accent-color); display: flex; justify-content: space-between; align-items: center; }
        .badge { background: rgba(16, 185, 129, 0.15); color: var(--success-color); padding: 0.25rem 0.75rem; border-radius: 9999px; font-size: 0.8rem; font-weight: 600; }
        .field-group { margin-bottom: 1rem; }
        .field-label { font-size: 0.75rem; text-transform: uppercase; letter-spacing: 0.05em; color: var(--text-muted); margin-bottom: 0.25rem; }
        .field-value { font-size: 1rem; font-weight: 500; }
        .skills-container { display: flex; flex-wrap: wrap; gap: 0.5rem; margin-top: 0.5rem; }
        .skill-tag { background: #334155; padding: 0.35rem 0.75rem; border-radius: 6px; font-size: 0.85rem; display: flex; align-items: center; gap: 0.5rem; }
        .skill-conf { font-size: 0.7rem; color: var(--accent-color); background: rgba(56, 189, 248, 0.1); padding: 2px 5px; border-radius: 4px; }
        table { width: 100%; border-collapse: collapse; margin-top: 0.5rem; font-size: 0.85rem; }
        th, td { text-align: left; padding: 0.6rem; border-bottom: 1px solid var(--border-color); }
        th { color: var(--text-muted); font-weight: 500; }
        pre { background: #090d16; padding: 1rem; border-radius: 8px; font-family: monospace; font-size: 0.85rem; overflow-x: auto; color: #a5f3fc; border: 1px solid #1e293b; }
        .tab-buttons { display: flex; gap: 0.5rem; margin-bottom: 1rem; }
        .tab-btn { background: #334155; color: var(--text-main); border: none; padding: 0.5rem 1rem; border-radius: 6px; cursor: pointer; font-size: 0.85rem; transition: all 0.2s; }
        .tab-btn.active { background: var(--accent-color); color: #0f172a; font-weight: 600; }
    </style>
</head>
<body>
    <header>
        <div>
            <h1>Candidate Profile Visualizer</h1>
            <div class="subtitle">Multi-Source Extraction, Provenance Tracking & Runtime Projection Engine</div>
        </div>
        <div class="badge" id="conf-badge">Confidence: --</div>
    </header>

    <div class="grid">
        <!-- Canonical Profile View -->
        <div class="card">
            <div class="card-header">
                <span>Unified Canonical Profile</span>
                <span style="font-size:0.8rem; color:var(--text-muted);" id="cand-id">ID: --</span>
            </div>

            <div class="field-group">
                <div class="field-label">Full Name</div>
                <div class="field-value" id="disp-name">--</div>
            </div>

            <div class="grid" style="grid-template-columns: 1fr 1fr; margin-bottom: 1rem;">
                <div>
                    <div class="field-label">Emails</div>
                    <div class="field-value" id="disp-emails">--</div>
                </div>
                <div>
                    <div class="field-label">Phones (E.164)</div>
                    <div class="field-value" id="disp-phones">--</div>
                </div>
            </div>

            <div class="field-group">
                <div class="field-label">Headline / Role</div>
                <div class="field-value" id="disp-headline">--</div>
            </div>

            <div class="field-group">
                <div class="field-label">Canonical Skills & Confidence</div>
                <div class="skills-container" id="disp-skills"></div>
            </div>

            <div class="field-group" style="margin-top: 1.5rem;">
                <div class="field-label">Field Provenance Log</div>
                <table>
                    <thead>
                        <tr><th>Field</th><th>Source</th><th>Method</th></tr>
                    </thead>
                    <tbody id="provenance-body"></tbody>
                </table>
            </div>
        </div>

        <!-- Projected JSON View & Controls -->
        <div class="card">
            <div class="card-header">
                <span>Runtime Output Projection</span>
            </div>
            <div class="tab-buttons">
                <button class="tab-btn active" onclick="showTab('canonical')">Canonical JSON</button>
                <button class="tab-btn" onclick="showTab('projected')">Custom Config JSON</button>
            </div>
            <pre id="json-viewer"></pre>
        </div>
    </div>

    <script>
        const canonicalData = __CANONICAL_JSON__;
        const projectedData = __PROJECTED_JSON__;

        document.getElementById('conf-badge').innerText = `Confidence: ${Math.round(canonicalData.overall_confidence * 100)}%`;
        document.getElementById('cand-id').innerText = canonicalData.candidate_id;
        document.getElementById('disp-name').innerText = canonicalData.full_name;
        document.getElementById('disp-emails').innerText = canonicalData.emails.join(', ') || 'None';
        document.getElementById('disp-phones').innerText = canonicalData.phones.join(', ') || 'None';
        document.getElementById('disp-headline').innerText = canonicalData.headline || 'None';

        const skillsContainer = document.getElementById('disp-skills');
        canonicalData.skills.forEach(s => {
            const tag = document.createElement('div');
            tag.className = 'skill-tag';
            tag.innerHTML = `<span>${s.name}</span><span class="skill-conf">${Math.round(s.confidence*100)}%</span>`;
            skillsContainer.appendChild(tag);
        });

        const provBody = document.getElementById('provenance-body');
        canonicalData.provenance.forEach(p => {
            const tr = document.createElement('tr');
            tr.innerHTML = `<td><strong>${p.field}</strong></td><td>${p.source}</td><td><code>${p.method}</code></td>`;
            provBody.appendChild(tr);
        });

        function showTab(tab) {
            document.querySelectorAll('.tab-btn').forEach(btn => btn.classList.remove('active'));
            if(tab === 'canonical') {
                event.target.classList.add('active');
                document.getElementById('json-viewer').innerText = JSON.stringify(canonicalData, null, 2);
            } else {
                event.target.classList.add('active');
                document.getElementById('json-viewer').innerText = JSON.stringify(projectedData, null, 2);
            }
        }

        document.getElementById('json-viewer').innerText = JSON.stringify(canonicalData, null, 2);
    </script>
</body>
</html>
"""

def generate_web_dashboard(canonical_dict: Dict[str, Any], projected_dict: Dict[str, Any], output_filepath: str):
    html_content = HTML_TEMPLATE.replace("__CANONICAL_JSON__", json.dumps(canonical_dict))\
                                .replace("__PROJECTED_JSON__", json.dumps(projected_dict))
    
    os.makedirs(os.path.dirname(os.path.abspath(output_filepath)), exist_ok=True)
    with open(output_filepath, "w", encoding="utf-8") as f:
        f.write(html_content)
