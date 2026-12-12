"""Build the files to keep on a computer from the dashboard's data.

Usage: python3 build_offline.py <d3.min.js path> <out_dir>
Reads data/schools.tsv, data/events.tsv and index.html next to this script and writes:
  Accounting_Workshops_Dashboard.html  - the dashboard as one self-contained file (works offline)
  Accounting_Workshops.xlsx            - Departments and Invitees sheets
  departments.csv, invitees.csv        - the same tables as CSV
"""
import csv
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def read_tsv(name):
    with open(os.path.join(HERE, "data", name)) as f:
        lines = f.read().rstrip("\n").split("\n")
    cols = lines[0].split("\t")
    rows = []
    for line in lines[1:]:
        vals = line.split("\t")
        rows.append({c: (vals[i] if i < len(vals) and vals[i] != "" else None) for i, c in enumerate(cols)})
    return cols, rows


# Stand-ins for the dashboard's theme tokens, so the page looks right outside Claude.
TOKENS = """
#dash-root { --color-fg:#1f1e1d; --color-fg-muted:#6b6a68; --color-bg:#ffffff; --color-panel:#fbfaf8;
  --color-border-line:#e5e2dc; --color-ok:#2f7d4f; --color-warn:#a86a00; --color-bad:#b3261e;
  --font-anthropic-sans: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif;
  --font-anthropic-serif: Georgia, "Times New Roman", serif;
  --cds-font-size-caption:12px; --cds-font-size-body:14px; --cds-font-size-heading:18px; --cds-font-size-title:28px;
  --cds-font-weight-medium:600; --cds-gap-xs:4px; --cds-gap-sm:8px; --cds-gap-md:12px; --cds-gap-lg:16px; --cds-gap-xl:24px;
  --cds-pad-xs:4px; --cds-pad-sm:8px; --cds-pad-md:12px; --cds-pad-lg:16px; --cds-pad-xl:24px; --cds-radius:8px;
  --cds-text-secondary:#6b6a68; --cds-surface-popover:#ffffff; --cds-border:#e5e2dc; --cds-shadow-popover:0 4px 16px rgba(0,0,0,.12);
  max-width: 1400px; margin: 0 auto; padding: 24px; background: var(--color-bg); color: var(--color-fg); }
@media (prefers-color-scheme: dark) { #dash-root { --color-fg:#f0eee9; --color-fg-muted:#a9a6a0; --color-bg:#1c1b1a;
  --color-panel:#252422; --color-border-line:#3a3835; --cds-text-secondary:#a9a6a0; --cds-surface-popover:#2b2a28; --cds-border:#3a3835; }
  body { background:#1c1b1a; } }
body { margin:0; }
.dash-select { font: inherit; padding: 6px 10px; border: 1px solid var(--color-border-line); border-radius: var(--cds-radius);
  background-color: var(--color-bg); color: var(--color-fg); }
.dash-skeleton { color: transparent; }
"""

# Minimal runtime: the page's scripts call dash.calc / dash.data / dash.draw.
SHIM = """
(function(){
  const raw = window.__AW_DATA__;
  const calcs = {}, draws = {};
  function data(id){
    if (raw[id]) return {status:'ok', data: raw[id]};
    const c = calcs[id];
    if (!c) return {status:'missing', data: []};
    return {status:'ok', data: c.fn(...c.inputs.map(i => data(i).data))};
  }
  function run(name){ document.querySelectorAll('[data-draw="'+name+'"]').forEach(el => draws[name](el)); }
  window.dash = {
    colors: ['#3d6fb6'],
    calc(id, o){ calcs[id] = o; },
    data, onData(f){ f(); },
    draw(name, f){ if (f) { draws[name] = f; } else if (draws[name]) { run(name); } },
    setLink(){}, params(){ return {}; }, setParams(){}, resetParams(){}
  };
  window.__AW_RUN__ = () => { for (const n in draws) run(n); };
  let t; window.addEventListener('resize', () => { clearTimeout(t); t = setTimeout(() => run('affil-chart'), 150); });
})();
"""


def main(d3_path, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    scols, schools = read_tsv("schools.tsv")
    ecols, events = read_tsv("events.tsv")
    checked = (schools[0].get("checked_at") or "")[:10] if schools else ""

    page = open(os.path.join(HERE, "index.html")).read()
    page = re.sub(r'<meta name="dash-[^"]*"[^>]*>\n?', "", page)
    payload = json.dumps({"schools": schools, "events": events}).replace("</", "<\\/")
    d3 = open(d3_path).read()
    doc = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Accounting Workshop Schedules — Fall 2026 / Spring 2027 (snapshot {checked})</title>
<style>{TOKENS}</style>
<script>{d3}</script>
<script>window.__AW_DATA__ = {payload};</script>
<script>{SHIM}</script>
</head><body><div id="dash-root">
{page}
<script>window.__AW_RUN__();</script>
</div></body></html>
"""
    with open(os.path.join(out_dir, "Accounting_Workshops_Dashboard.html"), "w") as f:
        f.write(doc)

    s_keep = ["school", "unit", "series_name", "monitor_url", "fall_status", "fall_count", "fall_url",
              "fall_note", "spring_status", "spring_count", "spring_url", "spring_note",
              "latest_year_listed", "notes", "checked_at"]
    e_keep = ["term", "date", "school", "speaker", "affiliation", "title", "coauthors", "note",
              "verified", "source_url"]
    for name, keep, rows in [("departments.csv", s_keep, schools), ("invitees.csv", e_keep, events)]:
        with open(os.path.join(out_dir, name), "w", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f)
            w.writerow(keep)
            for r in rows:
                w.writerow([r.get(c) or "" for c in keep])

    from openpyxl import Workbook
    from openpyxl.styles import Font
    wb = Workbook()
    for i, (title, keep, rows) in enumerate([("Departments", s_keep, schools), ("Invitees", e_keep, events)]):
        ws = wb.active if i == 0 else wb.create_sheet()
        ws.title = title
        ws.append(keep)
        for c in ws[1]:
            c.font = Font(bold=True)
        for r in rows:
            vals = []
            for c in keep:
                v = r.get(c) or ""
                vals.append(int(v) if c.endswith("_count") and v.isdigit() else v)
            ws.append(vals)
        ws.freeze_panes = "A2"
        ws.auto_filter.ref = ws.dimensions
        for col in ws.columns:
            width = max(len(str(c.value or "")) for c in col[:60])
            ws.column_dimensions[col[0].column_letter].width = min(max(10, width + 2), 60)
    wb.save(os.path.join(out_dir, "Accounting_Workshops.xlsx"))
    print("wrote", sorted(os.listdir(out_dir)))


if __name__ == "__main__":
    main(*sys.argv[1:3])
