#!/usr/bin/env python3
"""Bioscience Placement Tracker: build the site from data/placements.csv.

No AI, no paid APIs, standard library only.

  python3 tools/build.py                 validate the CSV, update statuses, rebuild the page
  python3 tools/build.py --check-links   also check every apply/source link (slow, ~10 min)
  python3 tools/build.py --export        one-off: pull the listings out of index.html into the CSV

data/placements.csv is the master list. The build writes data/placements.json and
refreshes the copy of the data embedded in index.html, so the page works on GitHub
Pages and when opened straight from a folder.
"""
import argparse, csv, datetime as dt, json, re, sys, urllib.request, urllib.error
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CSV_PATH = ROOT / "data" / "placements.csv"
META_PATH = ROOT / "data" / "meta.json"
JSON_PATH = ROOT / "data" / "placements.json"
INDEX = ROOT / "index.html"

# Column order in the CSV (and the JSON keys the page expects).
COLUMNS = [
    "id", "employer", "role", "type", "function", "sector",
    "subjects", "subject_tags", "broad_subjects", "any_degree",
    "locations", "country", "regions", "ni", "ireland",
    "duration", "start", "salary", "salary_num", "unpaid",
    "status", "opens", "closes", "confidence",
    "apply_url", "eligibility", "visa", "verified", "source_url",
    "description", "notes", "applicants", "added", "last_verified",
    "link_status", "link_checked",
]
LISTS = {"subjects", "subject_tags", "regions"}
BOOLS = {"broad_subjects", "any_degree", "ni", "ireland", "unpaid", "verified"}
DATES = {"opens", "closes", "added", "last_verified", "link_checked"}
REQUIRED = ["id", "employer", "role", "type", "status", "country", "regions"]
STATUSES = {"Open", "Rolling", "Closed", "Expected to open", "Unknown"}
TYPES = {"Placement year", "Summer internship", "Insight/spring week",
         "Research studentship", "Graduate scheme", "Graduate job"}
LIST_SEP, LOC_SEP = "; ", " | "


def loc_to_text(locs):
    return LOC_SEP.join(f"{l['name']} @ {l['lat']},{l['lon']}" for l in locs)


def text_to_loc(text, problems, rid):
    out = []
    for part in [p.strip() for p in text.split("|") if p.strip()]:
        m = re.match(r"^(.*?)\s*@\s*(-?\d+(?:\.\d+)?)\s*,\s*(-?\d+(?:\.\d+)?)$", part)
        if not m:
            problems.append(f"{rid}: location '{part}' should look like 'Belfast @ 54.597,-5.93'")
            continue
        out.append({"name": m.group(1), "lat": float(m.group(2)), "lon": float(m.group(3))})
    return out


def row_to_record(row, problems):
    rid = row.get("id", "").strip() or "(no id)"
    rec = {}
    for col in COLUMNS:
        v = (row.get(col) or "").strip()
        if col in LISTS:
            rec[col] = [x.strip() for x in v.split(";") if x.strip()]
        elif col in BOOLS:
            if v.lower() not in ("yes", "no", ""):
                problems.append(f"{rid}: {col} should be yes or no, not '{v}'")
            rec[col] = v.lower() == "yes"
        elif col == "locations":
            rec[col] = text_to_loc(v, problems, rid)
        elif col == "salary_num":
            if v and not re.fullmatch(r"\d+", v.replace(",", "")):
                problems.append(f"{rid}: salary_num should be a whole number, not '{v}'")
                rec[col] = None
            else:
                rec[col] = int(v.replace(",", "")) if v else None
        else:
            rec[col] = v
    for col in REQUIRED:
        if not rec[col]:
            problems.append(f"{rid}: missing {col}")
    for col in DATES:
        if rec[col] and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", rec[col]):
            problems.append(f"{rid}: {col} should be YYYY-MM-DD, not '{rec[col]}'")
    if rec["status"] and rec["status"] not in STATUSES:
        problems.append(f"{rid}: status '{rec['status']}' is not one of {sorted(STATUSES)}")
    if rec["type"] and rec["type"] not in TYPES:
        problems.append(f"{rid}: type '{rec['type']}' is not one of {sorted(TYPES)}")
    for col in ("apply_url", "source_url"):
        if rec[col] and not re.match(r"^https?://", rec[col]):
            problems.append(f"{rid}: {col} should start with http:// or https://")
    return rec


def record_to_row(rec):
    row = {}
    for col in COLUMNS:
        v = rec.get(col, "")
        if col in LISTS:
            row[col] = LIST_SEP.join(v or [])
        elif col in BOOLS:
            row[col] = "yes" if v else "no"
        elif col == "locations":
            row[col] = loc_to_text(v or [])
        elif col == "salary_num":
            row[col] = "" if v is None else str(v)
        else:
            row[col] = "" if v is None else str(v)
    return row


def embedded(name):
    text = INDEX.read_text(encoding="utf-8")
    m = re.search(rf"^const {name} = (.*);$", text, re.M)
    if not m:
        sys.exit(f"Could not find 'const {name} = ...;' in index.html")
    return json.loads(m.group(1))


def write_csv(records):
    CSV_PATH.parent.mkdir(exist_ok=True)
    with CSV_PATH.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS)
        w.writeheader()
        for r in records:
            w.writerow(record_to_row(r))


def read_csv():
    with CSV_PATH.open(newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def check_link(url):
    if not url:
        return ""
    req = urllib.request.Request(url, method="GET", headers={
        "User-Agent": "Mozilla/5.0 (BioPlacement-Tracker link check; github.com/matthewmeredith4-bit/BioPlacement-Tracker)"})
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            return "ok" if resp.status < 400 else f"dead {resp.status}"
    except urllib.error.HTTPError as e:
        # Many job sites block scripts (403/429) while working in a browser: don't call those dead.
        return f"blocked {e.code}" if e.code in (401, 403, 405, 429) else f"dead {e.code}"
    except Exception as e:  # timeouts, DNS, TLS
        return f"error {type(e).__name__}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--export", action="store_true")
    ap.add_argument("--check-links", action="store_true")
    ap.add_argument("--today", help="override today's date (YYYY-MM-DD), for testing")
    a = ap.parse_args()
    today = a.today or dt.date.today().isoformat()

    if a.export:
        roles, meta = embedded("EMBED_ROLES"), embedded("EMBED_META")
        for r in roles:
            r.setdefault("link_status", "")
            r.setdefault("link_checked", "")
        write_csv(roles)
        META_PATH.write_text(json.dumps(meta, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Exported {len(roles)} listings to {CSV_PATH.relative_to(ROOT)}")
        return

    problems, records = [], []
    for row in read_csv():
        records.append(row_to_record(row, problems))
    seen = {}
    for r in records:
        if r["id"] in seen:
            problems.append(f"{r['id']}: duplicate id")
        seen[r["id"]] = 1
    dupes = {}
    for r in records:
        key = (r["employer"].lower(), r["role"].lower(), r["type"])
        dupes.setdefault(key, []).append(r["id"])
    for key, ids in dupes.items():
        if len(ids) > 1:
            print(f"warning: possible duplicate listing {key[0]} / {key[1]}: {', '.join(ids)}")
    if problems:
        print("The CSV has problems; nothing was rebuilt:")
        for p in problems:
            print("  -", p)
        sys.exit(1)

    changed = 0
    for r in records:
        if r["status"] in ("Open", "Rolling") and r["closes"] and r["closes"] < today:
            r["status"] = "Closed"
            changed += 1
    if a.check_links:
        for i, r in enumerate(records, 1):
            r["link_status"] = check_link(r["apply_url"] or r["source_url"])
            r["link_checked"] = today
            if i % 25 == 0:
                print(f"checked {i}/{len(records)} links")
    write_csv(records)

    meta = json.loads(META_PATH.read_text(encoding="utf-8")) if META_PATH.exists() else {}
    meta["roles"] = len(records)
    meta["generated"] = today
    if a.check_links:
        meta["links_checked"] = today
    META_PATH.write_text(json.dumps(meta, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    JSON_PATH.write_text(json.dumps(records, ensure_ascii=False, indent=0) + "\n", encoding="utf-8")

    text = INDEX.read_text(encoding="utf-8")
    roles_js = json.dumps(records, ensure_ascii=False, separators=(",", ":"))
    meta_js = json.dumps(meta, ensure_ascii=False, separators=(",", ":"))
    text, n1 = re.subn(r"^const EMBED_ROLES = .*;$", lambda m: f"const EMBED_ROLES = {roles_js};", text, count=1, flags=re.M)
    text, n2 = re.subn(r"^const EMBED_META = .*;$", lambda m: f"const EMBED_META = {meta_js};", text, count=1, flags=re.M)
    if n1 != 1 or n2 != 1:
        sys.exit("Could not find the embedded data lines in index.html; nothing written to it.")
    INDEX.write_text(text, encoding="utf-8")
    dead = sum(1 for r in records if r["link_status"].startswith(("dead", "error")))
    print(f"Built {len(records)} listings; {changed} marked closed today"
          + (f"; {dead} links dead or unreachable" if a.check_links else ""))


if __name__ == "__main__":
    main()
