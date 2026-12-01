#!/usr/bin/env python3
"""Validate the benchmark BEFORE any AI output is evaluated.

For every spec it checks that:
  1. every mutant's edits apply cleanly (each 'find' string occurs exactly once),
  2. the reference implementation and every mutant compile,
  3. the hand-written oracle test suite passes 100% on the reference implementation,
  4. the oracle suite detects (kills) every mutant -> no equivalent / undetectable faults.

The oracle suites are never shown to the AI. They only prove that each seeded fault is a real,
observable deviation from the written specification.

Usage:  python3 harness/validate_benchmark.py [--backend junit|shim]
"""
import argparse
import csv
import sys

import common


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--backend", choices=["junit", "shim"], default="junit")
    ap.add_argument("--mutant-set", choices=["seeded", "auto"], default="seeded")
    ap.add_argument("--specs", nargs="*")
    args = ap.parse_args()

    specs = common.load_specs(args.specs, args.mutant_set)
    rows, problems = [], []
    for spec in specs:
        variants = common.build_variants(spec, rebuild=True)
        code = spec.oracle_file.read_text(encoding="utf-8")
        cls = spec.oracle_file.stem
        result = common.evaluate_suite(spec, code, cls, common.BUILD / "_oracle" / spec.id, args.backend, variants)
        if result["suite_status"] != "compiled":
            problems.append(f"{spec.id}: oracle did not compile\n{result['compile_output']}")
            continue
        score = common.score_suite(spec, result)
        ok_ref = score["false_alarm_tests"] == 0 and score["reference_status"] == "ok"
        if not ok_ref:
            problems.append(f"{spec.id}: oracle fails on reference: {result['variants']['reference']}")
        killed = [mid for mid, m in score["mutants"].items() if m["killed_clean"]]
        survived = [mid for mid, m in score["mutants"].items() if not m["killed_clean"]]
        for mid in survived:
            problems.append(f"{spec.id}: mutant {mid} NOT detected by oracle (possible equivalent mutant)")
        rows.append({
            "spec": spec.id, "requirements": spec.spec_text().count("- **R"),
            "oracle_tests": score["n_tests"], "oracle_pass_on_reference": ok_ref,
            "mutants": len(spec.mutants), "mutants_killed_by_oracle": len(killed),
        })
        print(f"{spec.id:28s} oracle tests={score['n_tests']:2d}  reference={'PASS' if ok_ref else 'FAIL'}  "
              f"mutants killed={len(killed)}/{len(spec.mutants)}")

    common.RESULTS.mkdir(exist_ok=True)
    out = common.RESULTS / ("benchmark_validation.csv" if args.mutant_set == "seeded" else "oracle_vs_auto_mutants.csv")
    with out.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    total_m = sum(r["mutants"] for r in rows)
    total_k = sum(r["mutants_killed_by_oracle"] for r in rows)
    print(f"\nTotal: {len(rows)} specs, {total_m} mutants, {total_k} killed by oracle. Backend: {args.backend}")
    print(f"Wrote {out.relative_to(common.ROOT)}")
    if problems:
        print("\nPROBLEMS:")
        for p in problems:
            print(" -", p)
        sys.exit(1)
    print("Benchmark valid.")


if __name__ == "__main__":
    main()
