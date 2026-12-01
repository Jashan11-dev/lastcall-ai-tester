#!/usr/bin/env python3
"""Summarise results/raw/*.csv into tables for the paper.

Metrics per condition:
  - suites collected / compiled (compilation rate)
  - tests per compiled suite
  - false alarms: tests failing on the CORRECT implementation; suites with >= 1 false alarm
  - fault detection: seeded faults killed by tests that pass on the reference ("clean" kills),
    reported both over all faults (non-compiling suites score 0) and over compiled suites only
  - detection by fault category, and per spec
  - paired comparison basic vs checklist on the same (run, spec, fault) with an exact
    two-sided sign (McNemar exact binomial) test on discordant pairs

Usage:  python3 harness/analyze.py [--results-dir results/raw]
Output: results/summary.md (+ results/summary_*.csv)
"""
import argparse
import csv
from collections import defaultdict
from math import comb
from pathlib import Path

import common


def read(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def pct(a, b):
    return f"{100 * a / b:.1f}%" if b else "n/a"


def sign_test_p(b, c):
    """Exact two-sided binomial test on discordant pairs (b vs c), p = 0.5."""
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    p = 2 * sum(comb(n, i) for i in range(k + 1)) / 2 ** n
    return min(1.0, p)


def md_table(header, rows):
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    lines += ["| " + " | ".join(str(x) for x in r) + " |" for r in rows]
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--results-dir", default=str(common.RESULTS / "raw"))
    ap.add_argument("--out", default=str(common.RESULTS / "summary.md"))
    args = ap.parse_args()
    rdir = Path(args.results_dir)
    suites = read(rdir / "suites.csv")
    mutants = read(rdir / "mutants.csv")
    conds = [c for c in common.CONDITIONS if any(s["condition"] == c for s in suites)]
    conds += sorted({s["condition"] for s in suites} - set(conds))
    runs = sorted({s["run"] for s in suites})

    out = [f"# Results summary\n\nRuns: {', '.join(runs)}  ·  Conditions: {', '.join(conds)}\n"]

    # ---- overall table
    overall = []
    csv_overall = []
    for c in conds:
        S = [s for s in suites if s["condition"] == c]
        M = [m for m in mutants if m["condition"] == c]
        collected = [s for s in S if s["suite_status"] != "missing"]
        compiled = [s for s in S if s["suite_status"] == "compiled"]
        tests = sum(int(s["n_tests"]) for s in compiled)
        fa_tests = sum(int(s["false_alarm_tests"]) for s in compiled)
        fa_suites = sum(1 for s in compiled if s["suite_has_false_alarm"] == "True")
        killed = sum(int(m["killed_clean"]) for m in M if m["suite_status"] != "missing")
        total_m = sum(1 for m in M if m["suite_status"] != "missing")
        killed_comp = sum(int(m["killed_clean"]) for m in M if m["suite_status"] == "compiled")
        total_comp = sum(1 for m in M if m["suite_status"] == "compiled")
        killed_raw = sum(int(m["killed_raw"]) for m in M if m["suite_status"] != "missing")
        row = {
            "condition": c, "suites_collected": len(collected), "suites_compiled": len(compiled),
            "compile_rate": pct(len(compiled), len(collected)),
            "tests_total": tests, "tests_per_suite": f"{tests / len(compiled):.1f}" if compiled else "n/a",
            "false_alarm_tests": f"{fa_tests} ({pct(fa_tests, tests)})",
            "suites_with_false_alarm": f"{fa_suites} ({pct(fa_suites, len(compiled))})",
            "faults_detected_all": f"{killed}/{total_m} ({pct(killed, total_m)})",
            "faults_detected_compiled": f"{killed_comp}/{total_comp} ({pct(killed_comp, total_comp)})",
            "faults_detected_raw": f"{killed_raw}/{total_m}",
        }
        csv_overall.append(row)
        overall.append(list(row.values()))
    out.append("## Overall\n")
    out.append(md_table(["Condition", "Suites", "Compiled", "Compile rate", "Tests", "Tests/suite",
                         "False-alarm tests", "Suites w/ false alarm", "Faults detected (all)",
                         "Faults detected (compiled only)", "Raw kills"], overall))
    out.append("\n*Faults detected* counts a seeded fault as detected only if a test that passes on the "
               "correct implementation fails on the faulty one. *Raw kills* counts any failing test.\n")

    # ---- suite status breakdown
    statuses = sorted({s["suite_status"] for s in suites})
    out.append("## Suite status\n")
    out.append(md_table(["Condition"] + statuses,
                        [[c] + [sum(1 for s in suites if s["condition"] == c and s["suite_status"] == st)
                                for st in statuses] for c in conds]))

    # ---- by category
    cats = sorted({m["category"] for m in mutants})
    out.append("\n## Fault detection by category (all collected suites)\n")
    rows = []
    for cat in cats:
        r = [cat]
        for c in conds:
            M = [m for m in mutants if m["condition"] == c and m["category"] == cat and m["suite_status"] != "missing"]
            k = sum(int(m["killed_clean"]) for m in M)
            r.append(f"{k}/{len(M)} ({pct(k, len(M))})")
        rows.append(r)
    out.append(md_table(["Category"] + conds, rows))

    # ---- per spec
    out.append("\n## Per specification (faults detected, summed over runs)\n")
    specs = sorted({s["spec"] for s in suites})
    rows, csv_spec = [], []
    for sp in specs:
        r = [sp]
        rec = {"spec": sp}
        for c in conds:
            M = [m for m in mutants if m["condition"] == c and m["spec"] == sp and m["suite_status"] != "missing"]
            S = [s for s in suites if s["condition"] == c and s["spec"] == sp]
            k = sum(int(m["killed_clean"]) for m in M)
            fa = sum(int(s["false_alarm_tests"]) for s in S)
            st = ",".join(sorted({s["suite_status"] for s in S}))
            r.append(f"{k}/{len(M)}" + (f" ⚠{fa} FA" if fa else "") + ("" if st == "compiled" else f" [{st}]"))
            rec[f"{c}_killed"] = k
            rec[f"{c}_faults"] = len(M)
            rec[f"{c}_false_alarm_tests"] = fa
        rows.append(r)
        csv_spec.append(rec)
    out.append(md_table(["Spec"] + conds, rows))
    out.append("\nFA = tests that fail on the correct implementation (false alarms).\n")

    # ---- paired comparison
    if "basic" in conds and "checklist" in conds:
        key = lambda m: (m["run"], m["spec"], m["mutant"])
        b_map = {key(m): m for m in mutants if m["condition"] == "basic" and m["suite_status"] != "missing"}
        c_map = {key(m): m for m in mutants if m["condition"] == "checklist" and m["suite_status"] != "missing"}
        both = neither = only_b = only_c = 0
        only_b_list, only_c_list = [], []
        for k in sorted(set(b_map) & set(c_map)):
            kb, kc = int(b_map[k]["killed_clean"]), int(c_map[k]["killed_clean"])
            if kb and kc:
                both += 1
            elif kb:
                only_b += 1
                only_b_list.append("/".join(k))
            elif kc:
                only_c += 1
                only_c_list.append("/".join(k))
            else:
                neither += 1
        p = sign_test_p(only_b, only_c)
        out.append("## Paired comparison (same run, spec and fault)\n")
        out.append(md_table(["", "Checklist detected", "Checklist missed"],
                            [["Basic detected", both, only_b], ["Basic missed", only_c, neither]]))
        out.append(f"\nDiscordant pairs: basic-only = {only_b}, checklist-only = {only_c}. "
                   f"Exact two-sided sign test p = {p:.4f} "
                   f"({'significant' if p < 0.05 else 'not significant'} at α = 0.05).\n")
        if only_b_list:
            out.append("Detected only by basic: " + ", ".join(only_b_list) + "\n")
        if only_c_list:
            out.append("Detected only by checklist: " + ", ".join(only_c_list) + "\n")
        undetected = [k for k in sorted(set(b_map) & set(c_map))
                      if not int(b_map[k]["killed_clean"]) and not int(c_map[k]["killed_clean"])]
        if undetected:
            out.append("\nMissed by both conditions: " + ", ".join("/".join(k) for k in undetected) + "\n")

    Path(args.out).write_text("\n".join(out) + "\n", encoding="utf-8")
    for name, rows in (("summary_overall.csv", csv_overall), ("summary_per_spec.csv", csv_spec)):
        with (Path(args.out).parent / name).open("w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)
    print("\n".join(out))
    print(f"\nWrote {args.out}")


if __name__ == "__main__":
    main()
