# Results summary

Runs: run2  ·  Conditions: basic, checklist

## Overall

| Condition | Suites | Compiled | Compile rate | Tests | Tests/suite | False-alarm tests | Suites w/ false alarm | Faults detected (all) | Faults detected (compiled only) | Raw kills |
|---|---|---|---|---|---|---|---|---|---|---|
| basic | 13 | 13 | 100.0% | 897 | 69.0 | 5 (0.6%) | 3 (23.1%) | 39/39 (100.0%) | 39/39 (100.0%) | 39/39 |
| checklist | 10 | 10 | 100.0% | 656 | 65.6 | 1 (0.2%) | 1 (10.0%) | 30/30 (100.0%) | 30/30 (100.0%) | 30/30 |

*Faults detected* counts a seeded fault as detected only if a test that passes on the correct implementation fails on the faulty one. *Raw kills* counts any failing test.

## Suite status

| Condition | compiled | missing |
|---|---|---|
| basic | 13 | 2 |
| checklist | 10 | 5 |

## Fault detection by category (all collected suites)

| Category | basic | checklist |
|---|---|---|
| boundary | 11/11 (100.0%) | 8/8 (100.0%) |
| missing-validation | 4/4 (100.0%) | 3/3 (100.0%) |
| rounding | 8/8 (100.0%) | 7/7 (100.0%) |
| wrong-logic | 16/16 (100.0%) | 12/12 (100.0%) |

## Per specification (faults detected, summed over runs)

| Spec | basic | checklist |
|---|---|---|
| S01_TabSplitter | 3/3 ⚠1 FA | 3/3 |
| S02_TipCalculator | 3/3 | 3/3 |
| S03_HappyHourPricer | 3/3 | 3/3 |
| S04_LastCallPolicy | 3/3 | 3/3 |
| S05_AgeVerifier | 3/3 | 3/3 |
| S06_TipPool | 3/3 | 3/3 |
| S07_DrinkTaxCalculator | 3/3 | 3/3 |
| S08_PourCostCalculator | 3/3 | 3/3 |
| S09_BlackjackHand | 3/3 | 3/3 |
| S10_BlackjackPayout | 3/3 ⚠3 FA | 3/3 ⚠1 FA |
| S11_ChipColorUp | 3/3 | 0/0 [missing] |
| S12_ShiftPayCalculator | 3/3 ⚠1 FA | 0/0 [missing] |
| S13_VenueCapacity | 3/3 | 0/0 [missing] |
| S14_RoulettePayout | 0/0 [missing] | 0/0 [missing] |
| S15_ParLevelOrdering | 0/0 [missing] | 0/0 [missing] |

FA = tests that fail on the correct implementation (false alarms).

## Paired comparison (same run, spec and fault)

|  | Checklist detected | Checklist missed |
|---|---|---|
| Basic detected | 30 | 0 |
| Basic missed | 0 | 0 |

Discordant pairs: basic-only = 0, checklist-only = 0. Exact two-sided sign test p = 1.0000 (not significant at α = 0.05).

