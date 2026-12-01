# Results summary

Runs: run1  ·  Conditions: basic, checklist

## Overall

| Condition | Suites | Compiled | Compile rate | Tests | Tests/suite | False-alarm tests | Suites w/ false alarm | Faults detected (all) | Faults detected (compiled only) | Raw kills |
|---|---|---|---|---|---|---|---|---|---|---|
| basic | 15 | 15 | 100.0% | 1058 | 70.5 | 4 (0.4%) | 2 (13.3%) | 45/45 (100.0%) | 45/45 (100.0%) | 45/45 |
| checklist | 15 | 15 | 100.0% | 943 | 62.9 | 2 (0.2%) | 1 (6.7%) | 45/45 (100.0%) | 45/45 (100.0%) | 45/45 |

*Faults detected* counts a seeded fault as detected only if a test that passes on the correct implementation fails on the faulty one. *Raw kills* counts any failing test.

## Suite status

| Condition | compiled |
|---|---|
| basic | 15 |
| checklist | 15 |

## Fault detection by category (all collected suites)

| Category | basic | checklist |
|---|---|---|
| boundary | 11/11 (100.0%) | 11/11 (100.0%) |
| missing-validation | 5/5 (100.0%) | 5/5 (100.0%) |
| rounding | 9/9 (100.0%) | 9/9 (100.0%) |
| wrong-logic | 20/20 (100.0%) | 20/20 (100.0%) |

## Per specification (faults detected, summed over runs)

| Spec | basic | checklist |
|---|---|---|
| S01_TabSplitter | 3/3 | 3/3 |
| S02_TipCalculator | 3/3 | 3/3 |
| S03_HappyHourPricer | 3/3 | 3/3 |
| S04_LastCallPolicy | 3/3 | 3/3 |
| S05_AgeVerifier | 3/3 | 3/3 |
| S06_TipPool | 3/3 | 3/3 |
| S07_DrinkTaxCalculator | 3/3 | 3/3 |
| S08_PourCostCalculator | 3/3 | 3/3 |
| S09_BlackjackHand | 3/3 | 3/3 |
| S10_BlackjackPayout | 3/3 ⚠3 FA | 3/3 ⚠2 FA |
| S11_ChipColorUp | 3/3 | 3/3 |
| S12_ShiftPayCalculator | 3/3 | 3/3 |
| S13_VenueCapacity | 3/3 | 3/3 |
| S14_RoulettePayout | 3/3 | 3/3 |
| S15_ParLevelOrdering | 3/3 ⚠1 FA | 3/3 |

FA = tests that fail on the correct implementation (false alarms).

## Paired comparison (same run, spec and fault)

|  | Checklist detected | Checklist missed |
|---|---|---|
| Basic detected | 45 | 0 |
| Basic missed | 0 | 0 |

Discordant pairs: basic-only = 0, checklist-only = 0. Exact two-sided sign test p = 1.0000 (not significant at α = 0.05).

