"""Join Microsoft's full score list to the BLS occupation table by SOC code.

Usage: python3 data/compare_all.py path/to/occupation.xlsx
Get the file from https://www.bls.gov/emp/ind-occ-matrix/occupation.xlsx in a browser.
"""
import csv
import json
import os
import random
import re
import sys
import xml.etree.ElementTree as ET
import zipfile

here = os.path.dirname(os.path.abspath(__file__))
N = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"


def sheets(path):
    z = zipfile.ZipFile(path)
    text = lambda e: "".join(t.text or "" for t in e.iter(N + "t"))
    shared = [text(s) for s in ET.fromstring(z.read("xl/sharedStrings.xml"))] if "xl/sharedStrings.xml" in z.namelist() else []
    rels = {r.get("Id"): r.get("Target") for r in ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))}
    for s in ET.fromstring(z.read("xl/workbook.xml")).iter(N + "sheet"):
        target = rels[s.get(R + "id")].lstrip("/")
        rows = []
        for row in ET.fromstring(z.read(target if target.startswith("xl/") else "xl/" + target)).iter(N + "row"):
            cells = {}
            for c in row.iter(N + "c"):
                v = c.find(N + "v")
                val = text(c) if c.get("t") == "inlineStr" else None if v is None else shared[int(v.text)] if c.get("t") == "s" else v.text
                if val is not None:
                    cells[re.match("[A-Z]+", c.get("r")).group()] = val.strip()
            rows.append(cells)
        yield s.get("name"), rows


def bls_table(path):
    for name, rows in sheets(path):
        for i, h in enumerate(rows):
            low = {k: re.sub(r"\s+", " ", v.lower()) for k, v in h.items()}
            code = next((k for k, v in low.items() if "matrix code" in v or "soc code" in v), None)
            pct = next((k for k, v in low.items() if "percent" in v and "change" in v), None)
            emp = next((k for k, v in low.items() if re.match(r"employment, 20\d\d", v)), None)
            kind = next((k for k, v in low.items() if "occupation type" in v), None)
            if code and pct and emp and kind:
                out = {}
                for r in rows[i + 1:]:
                    if r.get(kind, "").lower() != "line item":
                        continue
                    try:
                        out[r[code]] = (float(r[pct]), float(r[emp]))
                    except (KeyError, ValueError):
                        print("skipped row:", r)
                print(f"sheet {name!r}: {len(out)} line items; columns {h[pct]!r}, {h[emp]!r}")
                return out
    sys.exit("no sheet with a code, type, employment and percent change column")


def corr(rows, weighted=False):
    w = [r[3] if weighted else 1 for r in rows]
    mean = lambda k: sum(a * r[k] for a, r in zip(w, rows)) / sum(w)
    mx, my = mean(1), mean(2)
    cov = lambda i, mi, j, mj: sum(a * (r[i] - mi) * (r[j] - mj) for a, r in zip(w, rows))
    return cov(1, mx, 2, my) / (cov(1, mx, 1, mx) * cov(2, my, 2, my)) ** .5


bls = bls_table(sys.argv[1])
ms = {r["SOC Code"]: r for r in csv.DictReader(open(os.path.join(here, "ms_scores.csv")))}
rows = [(ms[c]["title"], float(ms[c]["ai_applicability_score"]), *bls[c]) for c in ms if c in bls]
with open(os.path.join(here, "all_jobs.csv"), "w", newline="") as f:
    out = csv.writer(f, lineterminator="\n")
    out.writerow(["soc", "title", "ai_score", "bls_change_pct", "employment_2025_thousands"])
    out.writerows([c, ms[c]["title"], ms[c]["ai_applicability_score"], *bls[c]] for c in ms if c in bls)
print(f"{len(ms)} scored occupations, {len(rows)} matched")
print("no BLS row:", "; ".join(f"{c} {ms[c]['title']}" for c in ms if c not in bls))
for j in json.load(open(os.path.join(here, "jobs.json"))):
    if j["soc"] in bls and abs(bls[j["soc"]][0] - j["bls"]) > .051:
        print("differs from jobs.json:", j["name"], j["bls"], bls[j["soc"]][0])
for label, w in (("each occupation counts once", False), ("weighted by employment", True)):
    r = corr(rows, w)
    print(f"{label}: r {r:.4f}, r squared {100 * r * r:.2f}%")
r = corr(sorted(rows, key=lambda r: -r[3])[10:], True)
print(f"weighted, without the ten largest: r {r:.4f}, r squared {100 * r * r:.2f}%")
for label, group in (("score under 0.15", [r for r in rows if r[1] < .15]), ("score 0.30 or more", [r for r in rows if r[1] >= .3])):
    print(f"{label}: {len(group)} jobs, mean {sum(r[2] for r in group) / len(group):+.2f}%, {sum(r[2] < 0 for r in group)} shrink")
random.seed(1)
mine = {j["soc"] for j in json.load(open(os.path.join(here, "jobs.json")))}
r64 = corr([(c, float(ms[c]["ai_applicability_score"]), *bls[c]) for c in mine if c in bls])
low = sum(corr(random.sample(rows, 64)) <= r64 for _ in range(20000))
print(f"the 64 picked jobs: r {r64:.4f}; random sets of 64 at or below that: {low / 200:.2f}%")
