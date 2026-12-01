# Manual review of "false alarm" tests (run1)

A *false alarm* is an AI-generated test that fails on the reference implementation, which is
supposed to be correct. The harness counts these automatically. All 6 run1 false alarms were then
inspected by hand. **The recorded numbers in `results/` are left unchanged**; this file documents
the post-hoc classification.

| Condition | Spec | Test | Input | Expected by AI test | Reference returned | Classification |
|---|---|---|---|---|---|---|
| basic | S10 | `largeBetNoOverflow` | bet 1,000,000,000, BLACKJACK | 1,500,000,000 | wrong value (int overflow in `betCents * 3`) | Reference defect |
| basic | S10 | `largeOddBetNoOverflow` | bet 1,000,000,001, BLACKJACK | 1,500,000,001 | wrong value (overflow) | Reference defect |
| basic | S10 | `maxValueNoOverflow` | bet Integer.MAX_VALUE, SURRENDER | −1,073,741,824 | +1,073,741,824 (overflow in `betCents + 1`) | Reference defect |
| checklist | S10 | `r1_blackjack_largeBet_resultFitsInInt` | bet 1,000,000,000, BLACKJACK | 1,500,000,000 | wrong value (overflow) | Reference defect |
| checklist | S10 | `r3_surrender_maxIntBet_losesCeilingOfHalf` | bet Integer.MAX_VALUE, SURRENDER | −1,073,741,824 | +1,073,741,824 (overflow) | Reference defect |
| basic | S15 | `largeShortfallDoesNotOverflowWhenRoundingUp` | (0, MAX_VALUE, MAX_VALUE) and (0, 2e9, 1e9) | MAX_VALUE; 2,000,000,000 | wrong value (overflow in `deficit + caseSize - 1`) | Reference defect |

**Finding.** In every case the mathematically correct answer fits in a Java `int`, the
specification does not limit the input range (unlike S02, which explicitly requires bills up to
10,000,000 cents), and the reference implementation overflows. The AI tests were therefore
**correct**: they exposed latent integer-overflow defects in the authors' reference
implementations and an under-specification in S10 and S15. The number of AI assertions that were
actually wrong is 0 in both conditions.

**Why the data were not changed.** Fixing the reference implementations after seeing the results
would change the benchmark after the fact. The seeded faults are unaffected (all were detected by
tests that pass on the reference), so the fault-detection results do not depend on this issue.
A corrected benchmark version (using `long` arithmetic in S10 and S15, or an explicit input range in
the specification) is listed as future work.

Source of the test list: `results/raw/details.json` (reference-variant outcomes).

## run2 (partial: 23 of 30 suites collected before the usage limit)

| Condition | Spec | Test | Classification |
|---|---|---|---|
| basic | S01 | `leftoverEqualsPeopleMinusOne`: expects split(13, 4) = [4, 4, 4, 3] | **Genuine AI error.** 13 / 4 = 3 remainder **1**, so the correct answer is [4, 3, 3, 3]. The AI's comment says "remainder 3". |
| basic | S12 | `grossPayTable` row 11: rate 1500, 750 min, expects 23500 | **Genuine AI error.** 12000 + 9000 + 1500 = **22500**. The AI's comment shows the right parts but the wrong sum. |
| basic | S10 | `maxBet`, `largeBetNoOverflow`, `largeEvenBetNoOverflow` | Reference defect (integer overflow), as in run1 |
| checklist | S10 | `r3_surrender_maxIntBet_returnsMinusHalfRoundedUp` | Reference defect (integer overflow), as in run1 |

Across run1 and run2 combined: genuine wrong assertions — basic 2, checklist 0; overflow
reference defects exposed — basic 7, checklist 3.
