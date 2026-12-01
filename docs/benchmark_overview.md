# Benchmark overview

15 specifications from bar and casino operations. Each has a written specification with
numbered requirements, a Java API, one correct reference implementation, three seeded faults
and a hidden oracle test suite (used only to prove each fault is detectable).

| Spec | Domain rule | Requirements | Faults |
|---|---|---|---|
| S01_TabSplitter | Tab Splitter | 6 | 3 |
| S02_TipCalculator | Tip Calculator | 5 | 3 |
| S03_HappyHourPricer | Happy Hour Pricer | 5 | 3 |
| S04_LastCallPolicy | Last Call Policy | 4 | 3 |
| S05_AgeVerifier | Age Verifier | 4 | 3 |
| S06_TipPool | Tip Pool | 5 | 3 |
| S07_DrinkTaxCalculator | Drink Tax Calculator | 5 | 3 |
| S08_PourCostCalculator | Pour Cost Calculator | 4 | 3 |
| S09_BlackjackHand | Blackjack Hand | 5 | 3 |
| S10_BlackjackPayout | Blackjack Payout | 5 | 3 |
| S11_ChipColorUp | Chip Colour-Up | 5 | 3 |
| S12_ShiftPayCalculator | Shift Pay Calculator | 5 | 3 |
| S13_VenueCapacity | Venue Capacity Counter | 5 | 3 |
| S14_RoulettePayout | Roulette Payout | 5 | 3 |
| S15_ParLevelOrdering | Par Level Ordering | 4 | 3 |

## Fault categories

| Category | Count |
|---|---|
| boundary | 11 |
| missing-validation | 5 |
| rounding | 9 |
| wrong-logic | 20 |

## Fault catalogue

| Spec | Fault | Category | Description |
|---|---|---|---|
| S01_TabSplitter | M1 | wrong-logic | Leftover cents go to the LAST persons instead of the first (violates R3). |
| S01_TabSplitter | M2 | rounding | Leftover cents are dropped, so shares do not sum to the total (violates R2/R3). |
| S01_TabSplitter | M3 | missing-validation | Negative totals are accepted instead of rejected (violates R6). |
| S02_TipCalculator | M1 | rounding | Truncates instead of rounding half up (violates R1). |
| S02_TipCalculator | M2 | boundary | Rejects percent = 100 (off-by-one on upper bound, violates R2). |
| S02_TipCalculator | M3 | missing-validation | Negative bills are accepted (violates R4). |
| S03_HappyHourPricer | M1 | boundary | 18:00 is treated as happy hour (end boundary inclusive, violates R1). |
| S03_HappyHourPricer | M2 | boundary | 15:00 is not treated as happy hour (start boundary exclusive, violates R1). |
| S03_HappyHourPricer | M3 | wrong-logic | Applies a 20% discount instead of 25% (violates R2). |
| S04_LastCallPolicy | M1 | wrong-logic | Midnight wrap-around mishandled: 00:00-00:29 reported CLOSED (violates R1). |
| S04_LastCallPolicy | M2 | boundary | Last call starts at 00:45 instead of 00:30 (violates R1/R2). |
| S04_LastCallPolicy | M3 | boundary | 11:00 is reported CLOSED (opening boundary exclusive, violates R1/R3). |
| S05_AgeVerifier | M1 | wrong-logic | Uses 18 as the legal age instead of 19 (violates R1). |
| S05_AgeVerifier | M2 | boundary | The 19th birthday itself is not counted as of age (violates R1). |
| S05_AgeVerifier | M3 | wrong-logic | Feb 29 birthdays roll to Feb 28 in non-leap years instead of Mar 1 (violates R2). |
| S06_TipPool | M1 | wrong-logic | Leftover cents go alphabetically, ignoring fractional remainders (violates R2). |
| S06_TipPool | M2 | rounding | Leftover cents are never handed out, so shares do not sum to the pool (violates R2/R3). |
| S06_TipPool | M3 | wrong-logic | Employees with 0 minutes are left out of the result (violates R4). |
| S07_DrinkTaxCalculator | M1 | wrong-logic | PST is charged on non-alcoholic items too (violates R2). |
| S07_DrinkTaxCalculator | M2 | rounding | Taxes are truncated instead of rounded half up (violates R3). |
| S07_DrinkTaxCalculator | M3 | rounding | For alcohol, a combined 15% is rounded once instead of rounding each tax separately (violates R3). |
| S08_PourCostCalculator | M1 | rounding | Divides cost by volume first (integer division), losing precision (violates R1). |
| S08_PourCostCalculator | M2 | missing-validation | Pours larger than the bottle are accepted (violates R4). |
| S08_PourCostCalculator | M3 | boundary | A bottle cost of 0 is accepted (violates R3). |
| S09_BlackjackHand | M1 | wrong-logic | Only one ace can be reduced from 11 to 1 (violates R2). |
| S09_BlackjackHand | M2 | wrong-logic | isBlackjack is true for any 21, not just two-card 21 (violates R4). |
| S09_BlackjackHand | M3 | boundary | The rank "10" is rejected (off-by-one on upper bound, violates R1). |
| S10_BlackjackPayout | M1 | wrong-logic | Blackjack pays 6:5 instead of 3:2 (violates R1). |
| S10_BlackjackPayout | M2 | rounding | Surrender half is rounded down (in the player's favour) instead of up (violates R3). |
| S10_BlackjackPayout | M3 | wrong-logic | A push returns the bet as a gain instead of 0 (violates R2). |
| S11_ChipColorUp | M1 | wrong-logic | No $1 chips: the remainder under $5 is dropped and key 1 is missing (violates R1/R2). |
| S11_ChipColorUp | M2 | wrong-logic | Chip values with a count of 0 are left out of the map (violates R2/R4). |
| S11_ChipColorUp | M3 | wrong-logic | The $25 chip is skipped, so the result does not use the fewest chips (violates R1/R2). |
| S12_ShiftPayCalculator | M1 | boundary | Double time starts after 10 hours instead of 12 (violates R2/R3). |
| S12_ShiftPayCalculator | M2 | wrong-logic | Overtime minutes are paid at straight time instead of 1.5x (violates R2). |
| S12_ShiftPayCalculator | M3 | rounding | Final pay is truncated instead of rounded half up (violates R4). |
| S13_VenueCapacity | M1 | boundary | Admits one guest over capacity (violates R2). |
| S13_VenueCapacity | M2 | missing-validation | leave() on an empty venue makes the count negative instead of throwing (violates R3). |
| S13_VenueCapacity | M3 | boundary | Constructor accepts a capacity of 0 (violates R1). |
| S14_RoulettePayout | M1 | wrong-logic | 0 counts as even, so EVEN bets win on 0 (violates R4). |
| S14_RoulettePayout | M2 | wrong-logic | Straight-up bets pay 36:1 instead of 35:1 (violates R1). |
| S14_RoulettePayout | M3 | wrong-logic | Red number table has 11 instead of 12 (violates R2). |
| S15_ParLevelOrdering | M1 | rounding | Rounds the shortfall DOWN to whole cases (violates R2). |
| S15_ParLevelOrdering | M2 | wrong-logic | Ignores case size and orders the exact shortfall (violates R2/R3). |
| S15_ParLevelOrdering | M3 | missing-validation | Negative onHand is accepted (violates R4). |
