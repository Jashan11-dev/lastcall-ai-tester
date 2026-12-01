#!/usr/bin/env python3
"""Evaluate every collected AI test suite against the reference and all seeded faults.

AI replies are read UNEDITED from ai_outputs/<condition>/<run>/<SpecId>.md|.txt|.java.
The Java code is extracted from the reply automatically (see common.extract_java); no manual
corrections are made. Suites that fail to compile are recorded as such.

Usage:  python3 harness/run_eval.py [--runs run1 run2] [--conditions basic checklist] [--backend junit]
Output: results/raw/suites.csv   one row per (condition, run, spec)
        results/raw/mutants.csv  one row per (condition, run, spec, mutant)
        results/raw/details.json full per-test outcomes and compiler messages
"""
import argparse
import csv
import json

import common


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", nargs="*", help="default: every run folder found")
    ap.add_argument("--conditions", nargs="*", default=common.CONDITIONS)
    ap.add_argument("--specs", nargs="*")
    ap.add_argument("--backend", choices=["junit", "shim"], default="junit")
    ap.add_argument("--mutant-set", choices=["seeded", "auto"], default="seeded")
    ap.add_argument("--outputs-dir", default=str(common.AI_OUTPUTS),
                    help="folder containing <condition>/<run>/ replies (default ai_outputs)")
    ap.add_argument("--results-dir", default=str(common.RESULTS / "raw"))
    args = ap.parse_args()

    common.AI_OUTPUTS = type(common.AI_OUTPUTS)(args.outputs_dir)
    specs = common.load_specs(args.specs, args.mutant_set)
    variants = {s.id: common.build_variants(s) for s in specs}

    runs = args.runs
    if not runs:
        runs = sorted({p.name for c in args.conditions if (common.AI_OUTPUTS / c).exists()
                       for p in (common.AI_OUTPUTS / c).iterdir() if p.is_dir()})
    if not runs:
        raise SystemExit(f"No AI outputs found under {common.AI_OUTPUTS}. Collect replies first.")

    suite_rows, mutant_rows, details = [], [], []
    for run in runs:
        for cond in args.conditions:
            for spec in specs:
                row = {"condition": cond, "run": run, "spec": spec.id, "source_file": "",
                       "suite_status": "", "extraction_notes": "", "n_tests": 0,
                       "false_alarm_tests": 0, "suite_has_false_alarm": False,
                       "mutants": len(spec.mutants), "killed_raw": 0, "killed_clean": 0}
                src = common.find_ai_output(cond, run, spec)
                detail = {"condition": cond, "run": run, "spec": spec.id}
                score = None
                if src is None:
                    row["suite_status"] = "missing"
                else:
                    row["source_file"] = str(src.relative_to(common.AI_OUTPUTS.parent)) \
                        if common.AI_OUTPUTS.parent in src.parents else str(src)
                    code, cls, notes = common.extract_java(src.read_text(encoding="utf-8"), spec.test_class)
                    row["extraction_notes"] = "; ".join(notes)
                    if code is None:
                        row["suite_status"] = "no_code"
                    else:
                        work = common.BUILD / "eval" / cond / run / spec.id
                        result = common.evaluate_suite(spec, code, cls, work, args.backend, variants[spec.id])
                        row["suite_status"] = result["suite_status"]
                        detail["compile_output"] = result["compile_output"][-4000:]
                        detail["variants"] = {k: v for k, v in result["variants"].items()}
                        score = common.score_suite(spec, result)
                        row["n_tests"] = score["n_tests"]
                        row["false_alarm_tests"] = score["false_alarm_tests"]
                        row["suite_has_false_alarm"] = score["false_alarm_tests"] > 0 or \
                            (score["compiled"] and score["reference_status"] != "ok")
                        row["killed_raw"] = sum(m["killed_raw"] for m in score["mutants"].values())
                        row["killed_clean"] = sum(m["killed_clean"] for m in score["mutants"].values())
                for m in spec.mutants:
                    ms = (score or {}).get("mutants", {}).get(m.id, {})
                    mutant_rows.append({
                        "condition": cond, "run": run, "spec": spec.id, "mutant": m.id,
                        "category": m.category, "suite_status": row["suite_status"],
                        "killed_raw": int(bool(ms.get("killed_raw"))),
                        "killed_clean": int(bool(ms.get("killed_clean"))),
                        "killing_tests": " ".join(t.split("#", 1)[-1] for t in ms.get("killing_tests", [])),
                    })
                suite_rows.append(row)
                details.append(detail)
                print(f"{run:6s} {cond:9s} {spec.id:26s} {row['suite_status']:14s} tests={row['n_tests']:3d} "
                      f"false_alarms={row['false_alarm_tests']:2d} killed={row['killed_clean']}/{row['mutants']}")

    out_dir = type(common.RESULTS)(args.results_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    for name, rows in (("suites.csv", suite_rows), ("mutants.csv", mutant_rows)):
        with (out_dir / name).open("w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)
    (out_dir / "details.json").write_text(json.dumps(details, indent=1), encoding="utf-8")
    print(f"\nWrote {out_dir}/suites.csv, mutants.csv, details.json (backend: {args.backend})")


if __name__ == "__main__":
    main()
