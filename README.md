# Last Call: Can AI Write Tests from Specifications Alone?

COMP 3520 Software Engineering, Assignment 4 (Research and Implementation), Thompson Rivers University.

**Research question.** When an AI assistant generates JUnit 5 tests from a written specification
*without seeing the implementation*, does a structured requirement-to-test checklist prompt detect
more seeded faults, and raise fewer false alarms on correct code, than a general test-writing prompt?

**Author:** Jashan Noor Singh (T00721748), individual submission.

---

## How the experiment works

```
spec.md + Java interface ──► prompt (basic | checklist) ──► AI (fresh chat) ──► JUnit test file
                                                                                    │
                     reference implementation (correct) ◄──── run every test ───────┤
                     3 seeded-fault implementations    ◄──── run every test ───────┘
```

* **Benchmark (`benchmark/`)**: 15 small Java components from bar and casino operations
  (tab splitting, tip pooling, BC liquor tax, last call, Serving It Right age check, blackjack
  and roulette payouts, chip colour-up, BC daily overtime, venue capacity, par-level ordering…).
  Each has a specification with numbered requirements (R1…Rn), a Java API, a correct reference
  implementation, **3 seeded faults** (45 in total) defined as source patches in `mutants.json`,
  and a hidden **oracle** test suite.
* **Ground truth is independent of the AI.** The faults and their expected behaviour come from the
  specification. `validate_benchmark.py` proves that the oracle suite passes on every reference
  implementation and detects all 45 faults, so none is an equivalent (undetectable) mutant.
  The AI never sees implementations, faults or oracle tests.
* **Conditions.** Both prompts contain identical output rules, specification and API. The
  `checklist` prompt adds a 9-item requirement-to-test checklist (requirements, examples,
  boundaries, invalid input, special values, rounding, state, spec-only expectations).
  See `prompts/`.
* **Measurements** (per suite, then aggregated per condition):
  * compilation success (no manual fixes)
  * number of tests
  * **false alarms**: tests that fail on the correct reference implementation
  * **faults detected**: a fault counts as detected only if a test that *passes on the
    reference* fails on the faulty version ("clean" kill), so wrong assertions cannot detect
    faults by accident; raw kills are also reported
  * detection by fault category (boundary / rounding / wrong-logic / missing-validation)
  * paired basic-vs-checklist comparison on the same faults with an exact sign (McNemar) test
  * requirement coverage, rated manually and independently by both team members (Cohen's kappa)

## Repository layout

| Path | Contents |
|---|---|
| `benchmark/Sxx_*/` | `spec.md`, `api/`, `reference/`, `mutants.json`, `oracle/` |
| `prompts/basic`, `prompts/checklist` | The exact prompts sent to the AI (generated) |
| `ai_outputs/<condition>/<run>/` | Unedited AI replies, plus `ai_outputs/run_log.csv` (model, date, collector) |
| `harness/` | Python scripts: prompt builder, collector, evaluator, analysis, validators |
| `results/` | `benchmark_validation.csv`, `raw/` (per-suite and per-fault CSVs, details JSON), `summary.md` |
| `docs/benchmark_overview.md` | Spec list and full seeded-fault catalogue |
| `devtools/junit-shim/` | Dev-only JUnit stand-in (see its README); **not used for the experiment** |

## Requirements

* JDK 17 or newer (`javac`, `java` on PATH). Tested with OpenJDK 21.
* Python 3.9 or newer (standard library only, no pip packages).
* Internet access once, to download the JUnit 5 console launcher (`./setup.sh`).
* macOS for the clipboard helper in `collect.py` (optional; replies can be saved manually).

## Reproducing the results

```bash
./setup.sh                                   # downloads lib/junit-platform-console-standalone.jar
python3 harness/validate_benchmark.py        # all 15 oracles pass, 45/45 faults detectable
python3 harness/selftest.py                  # pipeline self-test on synthetic fixtures
python3 harness/run_eval.py                  # evaluates every reply in ai_outputs/
python3 harness/analyze.py                   # writes results/summary.md
```

`make all` runs validate, evaluate and analyze. Everything is deterministic given the saved AI replies.

**Experiment 2 (operator mutants)** and the partial second run:

```bash
python3 harness/generate_mutants.py                                   # writes benchmark/*/auto_mutants.json (397 mutants)
python3 harness/run_eval.py --runs run1 --mutant-set auto --results-dir results/raw_auto
python3 harness/analyze.py --results-dir results/raw_auto --out results/summary_auto.md
python3 harness/run_eval.py --runs run2 --results-dir results/raw_run2_partial
python3 harness/analyze.py --results-dir results/raw_run2_partial --out results/summary_run2_partial.md
```

Surviving mutants were checked with a differential fuzzer (`harness/equivalence/EquivalenceFuzzer.java`);
see `results/surviving_mutants_review.csv` and `results/equivalence_fuzz.txt`. Every test that failed on
the reference implementation was reviewed by hand in `docs/false_alarm_review.md`.

## Key results

| | Basic | Checklist |
|---|---|---|
| Suites compiled (run1) | 15/15 | 15/15 |
| Seeded faults detected (Exp. 1) | 45/45 | 45/45 |
| Operator mutants killed (Exp. 2) | 389/397 (389/390 non-equivalent) | 389/397 (389/390 non-equivalent) |
| Tests / assertions | 1,058 / 655 | 943 / 880 |
| Genuinely wrong AI assertions (run1 + run2) | 2 | 0 |

Ten of the twelve tests that failed on the "correct" reference were correct AI tests exposing
integer-overflow defects in the reference implementations of S10 and S15.

## Collecting AI replies (data collection protocol)

1. `python3 harness/build_prompts.py` (prompts are already committed; this only regenerates them).
2. Use **one model for the whole run** and record its exact name. Turn off chat memory and
   custom instructions. Use a **new chat for every prompt** so earlier answers cannot leak.
3. Run the helper. It copies each prompt to the clipboard, then saves your copied reply
   unedited, alternating conditions so neither one always goes first:
   ```bash
   python3 harness/collect.py --run run1 --model "ChatGPT GPT-5 (free tier)" --collector "Jashan"
   ```
   Without macOS, paste each `prompts/<condition>/<Spec>.txt` into a new chat and save the full
   reply as `ai_outputs/<condition>/run1/<Spec>.md`.
4. **Never edit replies.** Code that does not compile counts as a failure. Any re-try or problem
   goes in the notes of `ai_outputs/run_log.csv` and must be reported in the paper.
5. Optional: repeat as `run2` (and `run3`) to measure how much the AI's answers vary between
   runs, or use a second model as a separate run.

## Threats to validity (summary)

The benchmark is small and was written by the authors. Seeded faults may not represent real
defects. Results depend on the model, its version and the date. Prompt wording matters. Fault
detection is not the same as test quality, and passing tests do not prove correctness. Read
`docs/benchmark_overview.md` for the full fault list.

## How the AI test suites were generated (run1)

Each of the 30 prompts was given to a **separate, freshly started Claude subagent** (Claude Opus 5.5,
Anthropic; 1 December 2026). Each subagent was only allowed to read its one prompt file and write
its reply; it never saw the implementations, seeded faults or oracle tests. This is equivalent to
pasting each prompt into a new chat. Replies are stored unedited in `ai_outputs/<condition>/run1/`.
Because the same model family also helped build the benchmark and harness, this is listed as a
threat to validity.

## AI use disclosure

AI assistance (Claude, Anthropic) was used to help design the benchmark, write the harness
scripts and draft documentation. All code was reviewed, run and verified by the authors. The
AI-generated **tests under study** were produced separately in fresh chats by the model recorded
in `ai_outputs/run_log.csv`.
