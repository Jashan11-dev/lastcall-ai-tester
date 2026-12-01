#!/usr/bin/env python3
"""Generate the prompt files for both experimental conditions.

Both conditions receive IDENTICAL output rules, specification text and Java API. The only
difference is that the 'checklist' condition adds a structured requirement-to-test checklist.
Implementations and oracle tests are never included.

Usage:  python3 harness/build_prompts.py
Output: prompts/basic/<SpecId>.txt, prompts/checklist/<SpecId>.txt
"""
import common

OUTPUT_RULES = """Output rules:
- Return exactly one complete Java file inside a single ```java code block.
- Name the test class `{test_class}`.
- Use only JUnit 5 (org.junit.jupiter.api.* and org.junit.jupiter.params.*) and the Java standard library. Do not use Mockito, AssertJ or Hamcrest.
- Do not add a package declaration.
- Do not implement or redefine the interface, the enums or `{impl}`. Create the object under test with `new {impl}(...)`."""

BASIC_TASK = """You will be given a specification and a Java API. You will NOT see the implementation.

Write JUnit 5 tests for `{impl}`."""

CHECKLIST_TASK = """You will be given a specification and a Java API. You will NOT see the implementation.

Write JUnit 5 tests for `{impl}`. Before writing, work through this checklist and make sure the test class covers every item that applies:

1. Requirements: write at least one test for every numbered requirement (R1, R2, ...) and put the requirement ID in the test method name or a comment.
2. Examples: turn every example in the specification into an exact assertion.
3. Boundaries: test values exactly at each boundary, one step inside and one step outside (range limits, start/end times, thresholds).
4. Invalid input: test every invalid input the specification mentions using assertThrows with the exact exception type.
5. Special values: test zero, empty, null, single-element and maximum cases that the specification mentions.
6. Rounding and arithmetic: where the specification describes rounding, choose inputs where the rounding direction changes the answer (exact halves, values just above and below .5).
7. State and sequences: for classes with state, test sequences of calls and check the state after each step, including after a rejected operation.
8. Specification only: work out every expected value by hand from the specification. Do not assume behaviour the specification does not state.
9. One behaviour per test, with a descriptive test name."""

TEMPLATE = """{task}

{rules}

=== SPECIFICATION ===
{spec}
=== JAVA API ===
{api}"""


def render(spec, condition):
    task = (BASIC_TASK if condition == "basic" else CHECKLIST_TASK).format(impl=spec.impl_class)
    rules = OUTPUT_RULES.format(test_class=spec.test_class, impl=spec.impl_class)
    api = "\n".join(f"// File: {p.name}\n{p.read_text(encoding='utf-8').strip()}\n" for p in spec.api_files)
    return TEMPLATE.format(task=task, rules=rules, spec=spec.spec_text().strip(), api=api)


def main():
    specs = common.load_specs()
    for condition in common.CONDITIONS:
        out_dir = common.PROMPTS / condition
        out_dir.mkdir(parents=True, exist_ok=True)
        for spec in specs:
            (out_dir / f"{spec.id}.txt").write_text(render(spec, condition), encoding="utf-8")
    print(f"Wrote {len(specs) * len(common.CONDITIONS)} prompts to {common.PROMPTS.relative_to(common.ROOT)}/")


if __name__ == "__main__":
    main()
