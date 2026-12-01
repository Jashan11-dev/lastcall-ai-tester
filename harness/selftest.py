#!/usr/bin/env python3
"""Self-test of the evaluation pipeline using SYNTHETIC fixture replies (not experiment data).

Fixtures are written to build/selftest/ and exercise each code path of run_eval/analyze:
  - a correct suite wrapped in a chat-style markdown reply  -> compiles, no false alarms, kills all
  - a suite with one wrong assertion                         -> counted as a false alarm
  - a suite that does not compile                           -> compile_error
  - a suite that redefines the class under test             -> redefines_cut
  - a reply without any Java code                           -> no_code
  - a missing reply                                         -> missing

Usage:  python3 harness/selftest.py [--backend junit|shim]
"""
import argparse
import csv
import shutil
import subprocess
import sys

import common

ST = common.BUILD / "selftest"


def oracle_as_reply(spec, rename_to):
    code = spec.oracle_file.read_text(encoding="utf-8").replace(spec.oracle_file.stem, rename_to)
    return f"Sure! Here are the tests:\n\n```java\npackage com.example;\n\n{code}\n```\n\nThese cover the requirements."


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--backend", choices=["junit", "shim"], default="junit")
    args = ap.parse_args()
    if ST.exists():
        shutil.rmtree(ST)
    specs = {s.id: s for s in common.load_specs(["S01", "S02", "S03", "S13"])}
    s01, s02, s03, s13 = specs["S01_TabSplitter"], specs["S02_TipCalculator"], specs["S03_HappyHourPricer"], specs["S13_VenueCapacity"]

    a = ST / "outputs" / "basic" / "fixture"
    b = ST / "outputs" / "checklist" / "fixture"
    a.mkdir(parents=True)
    b.mkdir(parents=True)
    # basic: S01 good, S02 wrong assertion, S03 compile error, S13 missing
    (a / f"{s01.id}.md").write_text(oracle_as_reply(s01, s01.test_class))
    (a / f"{s02.id}.md").write_text(oracle_as_reply(s02, s02.test_class).replace("assertEquals(150,", "assertEquals(151,"))
    (a / f"{s03.id}.md").write_text("```java\npublic class HappyHourPricerTest { void x() { int y = ; } }\n```")
    # checklist: S01 redefines CUT, S02 good, S03 no code, S13 good
    (b / f"{s01.id}.md").write_text("```java\nclass TabSplitterImpl {}\npublic class TabSplitterTest {}\n```")
    (b / f"{s02.id}.txt").write_text(oracle_as_reply(s02, s02.test_class))
    (b / f"{s03.id}.md").write_text("I'm sorry, I can't help with that.")
    (b / f"{s13.id}.java").write_text(oracle_as_reply(s13, s13.test_class))

    res = ST / "results"
    py = sys.executable
    subprocess.run([py, str(common.ROOT / "harness" / "run_eval.py"), "--backend", args.backend,
                    "--outputs-dir", str(ST / "outputs"), "--results-dir", str(res),
                    "--specs", "S01", "S02", "S03", "S13"], check=True)
    subprocess.run([py, str(common.ROOT / "harness" / "analyze.py"), "--results-dir", str(res),
                    "--out", str(res / "summary.md")], check=True, stdout=subprocess.DEVNULL)

    rows = {(r["condition"], r["spec"]): r for r in csv.DictReader(open(res / "suites.csv"))}
    expect = {
        ("basic", s01.id): ("compiled", 0, 3),
        ("basic", s02.id): ("compiled", 1, None),
        ("basic", s03.id): ("compile_error", 0, 0),
        ("basic", s13.id): ("missing", 0, 0),
        ("checklist", s01.id): ("redefines_cut", 0, 0),
        ("checklist", s02.id): ("compiled", 0, 3),
        ("checklist", s03.id): ("no_code", 0, 0),
        ("checklist", s13.id): ("compiled", 0, 3),
    }
    failures = []
    for k, (status, fa, killed) in expect.items():
        r = rows[k]
        if r["suite_status"] != status:
            failures.append(f"{k}: status {r['suite_status']} != {status}")
        if int(r["false_alarm_tests"]) != fa:
            failures.append(f"{k}: false alarms {r['false_alarm_tests']} != {fa}")
        if killed is not None and int(r["killed_clean"]) != killed:
            failures.append(f"{k}: killed {r['killed_clean']} != {killed}")
    if failures:
        print("SELFTEST FAILED:\n - " + "\n - ".join(failures))
        sys.exit(1)
    print(f"\nSelftest passed ({len(expect)} fixture cases, backend {args.backend}).")


if __name__ == "__main__":
    main()
