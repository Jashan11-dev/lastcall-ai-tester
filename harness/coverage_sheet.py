#!/usr/bin/env python3
"""Manual requirement-coverage rating (done independently by BOTH team members).

  make   creates results/manual/requirement_coverage_<rater>.csv with one row per
         (condition, run, spec, requirement) for every compiled suite. Each rater opens the
         AI test file and marks covered = 1 if at least one test meaningfully checks that
         requirement, else 0. Raters should not look at each other's sheet or the condition
         label while rating if possible (sort by spec, not condition).
  agree  computes percentage agreement and Cohen's kappa between two raters and writes the
         consensus requirement coverage per condition (disagreements must be resolved and
         recorded in a 'final' sheet).

Usage:
  python3 harness/coverage_sheet.py make --rater jashan
  python3 harness/coverage_sheet.py make --rater partner
  python3 harness/coverage_sheet.py agree --a jashan --b partner
  python3 harness/coverage_sheet.py summary --sheet final
"""
import argparse
import csv
import re
from collections import defaultdict

import common

MANUAL = common.RESULTS / "manual"


def requirements(spec):
    return re.findall(r"- \*\*(R\d+)\*\*", spec.spec_text())


def load(name):
    with (MANUAL / f"requirement_coverage_{name}.csv").open(newline="") as f:
        return list(csv.DictReader(f))


def cmd_make(args):
    suites = list(csv.DictReader(open(common.RESULTS / "raw" / "suites.csv", newline="")))
    specs = {s.id: s for s in common.load_specs()}
    MANUAL.mkdir(parents=True, exist_ok=True)
    out = MANUAL / f"requirement_coverage_{args.rater}.csv"
    if out.exists():
        raise SystemExit(f"{out} already exists; not overwriting.")
    rows = []
    for s in sorted(suites, key=lambda r: (r["spec"], r["run"], r["condition"])):
        if s["suite_status"] != "compiled":
            continue
        for req in requirements(specs[s["spec"]]):
            rows.append({"spec": s["spec"], "run": s["run"], "condition": s["condition"],
                         "test_file": s["source_file"], "requirement": req, "covered": "", "notes": ""})
    with out.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(f"Wrote {out.relative_to(common.ROOT)} ({len(rows)} rows). Fill 'covered' with 1 or 0.")


def cmd_agree(args):
    a, b = load(args.a), load(args.b)
    key = lambda r: (r["spec"], r["run"], r["condition"], r["requirement"])
    bm = {key(r): r["covered"].strip() for r in b}
    pairs = [(r["covered"].strip(), bm.get(key(r), "")) for r in a]
    pairs = [(x, y) for x, y in pairs if x in ("0", "1") and y in ("0", "1")]
    n = len(pairs)
    if not n:
        raise SystemExit("No rows rated by both raters yet.")
    agree = sum(x == y for x, y in pairs) / n
    pa1 = sum(x == "1" for x, _ in pairs) / n
    pb1 = sum(y == "1" for _, y in pairs) / n
    pe = pa1 * pb1 + (1 - pa1) * (1 - pb1)
    kappa = (agree - pe) / (1 - pe) if pe < 1 else 1.0
    print(f"Rated by both: {n}. Agreement: {agree:.1%}. Cohen's kappa: {kappa:.3f}")
    dis = [key(r) for r in a if r["covered"].strip() != bm.get(key(r), "").strip()]
    if dis:
        print(f"{len(dis)} disagreements to resolve (copy one sheet to requirement_coverage_final.csv and fix):")
        for d in dis:
            print("  ", "/".join(d))


def cmd_summary(args):
    rows = load(args.sheet)
    tot, cov = defaultdict(int), defaultdict(int)
    for r in rows:
        if r["covered"].strip() in ("0", "1"):
            tot[r["condition"]] += 1
            cov[r["condition"]] += int(r["covered"])
    for c in sorted(tot):
        print(f"{c:10s} requirements covered: {cov[c]}/{tot[c]} ({cov[c] / tot[c]:.1%})")


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    m = sub.add_parser("make"); m.add_argument("--rater", required=True)
    g = sub.add_parser("agree"); g.add_argument("--a", required=True); g.add_argument("--b", required=True)
    s = sub.add_parser("summary"); s.add_argument("--sheet", default="final")
    args = ap.parse_args()
    {"make": cmd_make, "agree": cmd_agree, "summary": cmd_summary}[args.cmd](args)


if __name__ == "__main__":
    main()
