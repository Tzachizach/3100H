"""Flatten the per-group research JSON into the two TSV files the dashboard reads.

Usage: python3 build_tsv.py <results_dir> <out_dir> <checked_at_iso>
  results_dir  folder holding group*.json (one object per department)
  out_dir      where schools.tsv, events.tsv and snapshot.json are written
"""
import glob
import json
import os
import sys

# Departments kept in the research notes but not shown on the dashboard.
# Ohio State is the home department: its own invitations are known.
EXCLUDE = {"The Ohio State University"}

TERMS = [("fall2026", "Fall 2026"), ("spring2027", "Spring 2027")]
STATUS_LABEL = {
    "posted": "Posted",
    "partial": "Partial",
    "tbd_only": "Dates only / TBD",
    "not_found": "Not found",
    "unreachable": "Site unreachable",
    "login_required": "Login required",
    "blocked": "Site blocks automated check",
}


SPEAKER_ALIASES = {
    "John Manuel Barrios": "John Barrios",
    "Joe Pacelli": "Joseph Pacelli",
    "Ethan C. Rouen": "Ethan Rouen",
    "Beth Blankspoor": "Elizabeth Blankespoor",
    "Beth Blankespoor": "Elizabeth Blankespoor",
    "Li Azinovic Yang": "Li Azinovic-Yang",
}

# Ordered (substring, canonical home institution); first match wins.
HOME_RULES = [
    ("booth", "Chicago Booth"), ("university of chicago", "Chicago Booth"),
    ("columbia", "Columbia"), ("harvard", "Harvard"), ("stanford", "Stanford"),
    ("wharton", "Wharton"), ("upenn", "Wharton"), ("yale", "Yale"),
    ("mendoza", "Notre Dame"), ("notre dame", "Notre Dame"),
    ("kenan-flagler", "UNC"), ("north carolina", "UNC"),
    ("fisher", "Ohio State"), ("ohio state", "Ohio State"),
    ("marshall", "USC"), ("usc", "USC"), ("eccles", "Utah"), ("utah", "Utah"),
    ("zicklin", "Baruch"), ("baruch", "Baruch"), ("tilburg", "Tilburg"),
    ("nyu", "NYU"), ("new york university", "NYU"), ("stern", "NYU"),
    ("michigan", "Michigan"), ("duke", "Duke"), ("hong kong university of science", "HKUST"),
    ("texas a&m", "Texas A&M"), ("university of texas", "UT Austin"), ("texas at austin", "UT Austin"),
    ("illinois", "Illinois"), ("washington university", "WashU Olin"), ("olin", "WashU Olin"),
    ("university of washington", "Washington"), ("notre", "Notre Dame"),
    ("indiana", "Indiana"), ("kelley", "Indiana"), ("miami", "Miami"),
    ("boston college", "Boston College"), ("pittsburgh", "Pittsburgh"), ("pitt", "Pittsburgh"),
    ("colorado", "Colorado"), ("brigham young", "BYU"), ("arizona state", "Arizona State"),
    ("calgary", "Calgary"), ("georgetown", "Georgetown"), ("virginia", "Virginia"), ("darden", "Virginia"),
    ("london business school", "London Business School"), ("lse", "LSE"),
    ("oxford", "Oxford"), ("zurich", "Zurich"), ("bocconi", "Bocconi"), ("iese", "IESE"),
    ("georgia", "Georgia"), ("uic", "UIC"),
    ("toronto", "Toronto"), ("mit sloan", "MIT"), ("massachusetts institute", "MIT"),
    ("berkeley", "Berkeley"), ("haas", "Berkeley"), ("emory", "Emory"), ("rice university", "Rice"),
    ("wisconsin", "Wisconsin"), ("amsterdam", "Amsterdam"), ("city university of hong kong", "CityU Hong Kong"),
]


def home_of(aff):
    a = (aff or "").lower()
    for key, canon in HOME_RULES:
        if key in a:
            return canon
    return (aff or "").strip()


def clean(v):
    if v is None:
        return ""
    return " ".join(str(v).replace("\t", " ").split())


def main(results_dir, out_dir, checked_at):
    depts = []
    for path in sorted(glob.glob(os.path.join(results_dir, "group*.json"))):
        with open(path) as f:
            depts.extend(json.load(f))
    depts = [d for d in depts if d["school"] not in EXCLUDE]
    depts.sort(key=lambda d: d["school"])

    school_cols = ["school", "unit", "series_name", "monitor_url",
                   "fall_status", "fall_count", "fall_url", "fall_note", "fall_verified",
                   "spring_status", "spring_count", "spring_url", "spring_note", "spring_verified",
                   "latest_year_listed", "notes", "checked_at"]
    event_cols = ["id", "school", "term", "date", "speaker", "speaker_std", "affiliation",
                  "home", "title", "coauthors", "note", "verified", "source_url"]
    srows, erows = [], []
    for d in depts:
        row = {"school": d["school"], "unit": d.get("unit"),
               "series_name": d.get("series_name"),
               "monitor_url": d.get("monitor_url"),
               "latest_year_listed": d.get("latest_year_listed"),
               "notes": d.get("notes"), "checked_at": checked_at}
        for key, label in TERMS:
            t = d.get(key) or {}
            pre = "fall" if key.startswith("fall") else "spring"
            # Slots the page marks as internal presenter slots are not outside invitees.
            evs = [e for e in (t.get("events") or []) if not e.get("slot")]
            row[pre + "_status"] = STATUS_LABEL.get(t.get("status"), t.get("status") or "Not found")
            row[pre + "_count"] = len(evs)
            row[pre + "_url"] = t.get("source_url")
            row[pre + "_note"] = t.get("note")
            row[pre + "_verified"] = "yes" if t.get("verified") else "no"
            for e in evs:
                erows.append({"school": d["school"], "term": label,
                              "date": e.get("date"), "speaker": e.get("speaker"),
                              "speaker_std": SPEAKER_ALIASES.get(clean(e.get("speaker")), clean(e.get("speaker"))),
                              "affiliation": e.get("affiliation"),
                              "home": home_of(e.get("affiliation")),
                              "note": "; ".join(x for x in [e.get("quarter"), e.get("status_note")] if x),
                              "title": e.get("title"),
                              "coauthors": e.get("coauthors"),
                              "verified": "yes" if e.get("verified") else "search only",
                              "source_url": e.get("source_url") or t.get("source_url")})
        srows.append(row)
    erows.sort(key=lambda e: (e["term"] != "Fall 2026", str(e["date"] or ""), e["school"]))
    for i, e in enumerate(erows, 1):
        e["id"] = "e%03d" % i

    os.makedirs(out_dir, exist_ok=True)
    for name, cols, rows in [("schools.tsv", school_cols, srows), ("events.tsv", event_cols, erows)]:
        with open(os.path.join(out_dir, name), "w") as f:
            f.write("\t".join(cols) + "\n")
            for r in rows:
                f.write("\t".join(clean(r.get(c)) for c in cols) + "\n")
    with open(os.path.join(out_dir, "snapshot.json"), "w") as f:
        json.dump({"checked_at": checked_at, "departments": depts}, f, indent=1)
    print(len(srows), "departments,", len(erows), "events")


if __name__ == "__main__":
    main(*sys.argv[1:4])
