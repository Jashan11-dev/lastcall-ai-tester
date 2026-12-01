# Results summary

Runs: run1  ·  Conditions: basic, checklist

## Overall

| Condition | Suites | Compiled | Compile rate | Tests | Tests/suite | False-alarm tests | Suites w/ false alarm | Faults detected (all) | Faults detected (compiled only) | Raw kills |
|---|---|---|---|---|---|---|---|---|---|---|
| basic | 15 | 15 | 100.0% | 1058 | 70.5 | 4 (0.4%) | 2 (13.3%) | 389/397 (98.0%) | 389/397 (98.0%) | 390/397 |
| checklist | 15 | 15 | 100.0% | 943 | 62.9 | 2 (0.2%) | 1 (6.7%) | 389/397 (98.0%) | 389/397 (98.0%) | 389/397 |

*Faults detected* counts a seeded fault as detected only if a test that passes on the correct implementation fails on the faulty one. *Raw kills* counts any failing test.

## Suite status

| Condition | compiled |
|---|---|
| basic | 15 |
| checklist | 15 |

## Fault detection by category (all collected suites)

| Category | basic | checklist |
|---|---|---|
| AOR | 59/59 (100.0%) | 59/59 (100.0%) |
| BLR | 2/2 (100.0%) | 2/2 (100.0%) |
| CRP | 183/189 (96.8%) | 183/189 (96.8%) |
| LCR | 24/24 (100.0%) | 24/24 (100.0%) |
| ROR | 118/120 (98.3%) | 118/120 (98.3%) |
| UOI | 3/3 (100.0%) | 3/3 (100.0%) |

## Per specification (faults detected, summed over runs)

| Spec | basic | checklist |
|---|---|---|
| S01_TabSplitter | 18/18 | 18/18 |
| S02_TipCalculator | 18/18 | 18/18 |
| S03_HappyHourPricer | 47/47 | 47/47 |
| S04_LastCallPolicy | 36/36 | 36/36 |
| S05_AgeVerifier | 20/24 | 20/24 |
| S06_TipPool | 25/26 | 25/26 |
| S07_DrinkTaxCalculator | 21/21 | 21/21 |
| S08_PourCostCalculator | 21/22 | 21/22 |
| S09_BlackjackHand | 37/37 | 37/37 |
| S10_BlackjackPayout | 17/17 ⚠3 FA | 17/17 ⚠2 FA |
| S11_ChipColorUp | 13/13 | 13/13 |
| S12_ShiftPayCalculator | 40/41 | 40/41 |
| S13_VenueCapacity | 11/11 | 11/11 |
| S14_RoulettePayout | 45/45 | 45/45 |
| S15_ParLevelOrdering | 20/21 ⚠1 FA | 20/21 |

FA = tests that fail on the correct implementation (false alarms).

## Paired comparison (same run, spec and fault)

|  | Checklist detected | Checklist missed |
|---|---|---|
| Basic detected | 389 | 0 |
| Basic missed | 0 | 8 |

Discordant pairs: basic-only = 0, checklist-only = 0. Exact two-sided sign test p = 1.0000 (not significant at α = 0.05).


Missed by both conditions: run1/S05_AgeVerifier/A14, run1/S05_AgeVerifier/A15, run1/S05_AgeVerifier/A16, run1/S05_AgeVerifier/A17, run1/S06_TipPool/A20, run1/S08_PourCostCalculator/A05, run1/S12_ShiftPayCalculator/A37, run1/S15_ParLevelOrdering/A12

