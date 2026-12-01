#!/usr/bin/env python3
"""Write docs/benchmark_overview.md: specs, requirement counts and the seeded-fault catalogue."""
import re
from collections import Counter

import common


def main():
    specs = common.load_specs()
    lines = ["# Benchmark overview", "",
             "15 specifications from bar and casino operations. Each has a written specification with",
             "numbered requirements, a Java API, one correct reference implementation, three seeded faults",
             "and a hidden oracle test suite (used only to prove each fault is detectable).", "",
             "| Spec | Domain rule | Requirements | Faults |", "|---|---|---|---|"]
    cats = Counter()
    for s in specs:
        title = s.spec_text().splitlines()[0].split("·", 1)[-1].strip()
        reqs = len(re.findall(r"- \*\*R\d+\*\*", s.spec_text()))
        lines.append(f"| {s.id} | {title} | {reqs} | {len(s.mutants)} |")
        cats.update(m.category for m in s.mutants)
    lines += ["", "## Fault categories", "", "| Category | Count |", "|---|---|"]
    lines += [f"| {c} | {n} |" for c, n in sorted(cats.items())]
    lines += ["", "## Fault catalogue", "", "| Spec | Fault | Category | Description |", "|---|---|---|---|"]
    for s in specs:
        for m in s.mutants:
            lines.append(f"| {s.id} | {m.id} | {m.category} | {m.description} |")
    out = common.ROOT / "docs" / "benchmark_overview.md"
    out.parent.mkdir(exist_ok=True)
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {out.relative_to(common.ROOT)}  categories: {dict(cats)}")


if __name__ == "__main__":
    main()
