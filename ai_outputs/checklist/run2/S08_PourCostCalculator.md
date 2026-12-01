Here is how I worked through the checklist before writing the tests. I worked out every expected value by hand.

**Requirements**
- R1: exact value = `bottleCostCents * pourMl / bottleMl`, rounded to the nearest cent, with exact halves rounding up.
- R2: a pour equal to the bottle returns the bottle cost.
- R3: any argument <= 0 throws `IllegalArgumentException`.
- R4: `pourMl > bottleMl` throws `IllegalArgumentException`.

**Example from the spec**
- (3499, 750, 45): 3499 * 45 = 157455, and 157455 / 750 = 209.94, which rounds to **210**.

**Rounding cases** (chosen so the rounding direction changes the answer)
- (1500, 1000, 1): 1.5 → 2 (exact half rounds up)
- (1499, 1000, 1): 1.499 → 1 (just below half)
- (1501, 1000, 1): 1.501 → 2 (just above half)
- (5, 4, 2): 10/4 = 2.5 → 3 (half-even rounding would give 2)
- (1, 4, 2): 2/4 = 0.5 → 1 (half-even would give 0; truncation would give 0)
- (1000, 300, 1): 3.333 → 3 (rounds down)
- (1000, 700, 30): 42.857 → 43 (rounds up)
- (1, 3, 1): 0.333 → 0 (rounds to zero)
- (1000, 750, 30): 40 exactly, with no rounding

**Multiply before divide**
- (100, 3, 2): 200/3 = 66.67 → 67. Dividing first gives 100/3 = 33, then 33 * 2 = 66.
- (3499, 750, 45): dividing first gives 3499/750 = 4, then 4 * 45 = 180, not 210.

**Boundaries**
- R3: each argument at 0 (invalid), -1 (invalid) and 1 (valid). I also used `Integer.MIN_VALUE` as an extreme invalid value.
- R4: pour = bottle - 1 is valid: (750, 750, 749) → 749. Pour = bottle is valid (R2). Pour = bottle + 1 is invalid.
- Smallest valid input: (1, 1, 1) → 1.

The spec says nothing about overflow or the largest values, so I did not test that. The calculator has no state, so the sequence item does not apply. Instead I added one test that calls it again after a rejected call.

```java
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;
import org.junit.jupiter.params.provider.ValueSource;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

class PourCostCalculatorTest {

    private PourCostCalculator newCalc() {
        return new PourCostCalculatorImpl();
    }

    // ---------------------------------------------------------------
    // R1 - basic formula and the specification example
    // ---------------------------------------------------------------

    @Test
    @DisplayName("R1 spec example: (3499, 750, 45) -> 209.94 -> 210")
    void r1_specExample_3499_750_45_returns210() {
        assertEquals(210, newCalc().costPerPourCents(3499, 750, 45));
    }

    @Test
    @DisplayName("R1: exact division needs no rounding: (1000, 750, 30) -> 40")
    void r1_exactDivision_returnsExactValue() {
        assertEquals(40, newCalc().costPerPourCents(1000, 750, 30));
    }

    @Test
    @DisplayName("R1: multiply before divide: (100, 3, 2) -> 66.67 -> 67, not 66")
    void r1_multipliesBeforeDividing_noPrecisionLoss() {
        assertEquals(67, newCalc().costPerPourCents(100, 3, 2));
    }

    @Test
    @DisplayName("R1: multiply before divide: spec example would be 180 if dividing first")
    void r1_specExample_notComputedByDividingFirst() {
        // 3499 / 750 = 4 (integer), * 45 = 180 -> wrong; correct is 210
        int result = newCalc().costPerPourCents(3499, 750, 45);
        assertEquals(210, result);
    }

    // ---------------------------------------------------------------
    // R1 - rounding
    // ---------------------------------------------------------------

    @Test
    @DisplayName("R1 rounding: exact half rounds up: 1.5 -> 2")
    void r1_exactHalf_roundsUp_1point5() {
        assertEquals(2, newCalc().costPerPourCents(1500, 1000, 1));
    }

    @Test
    @DisplayName("R1 rounding: just below half rounds down: 1.499 -> 1")
    void r1_justBelowHalf_roundsDown() {
        assertEquals(1, newCalc().costPerPourCents(1499, 1000, 1));
    }

    @Test
    @DisplayName("R1 rounding: just above half rounds up: 1.501 -> 2")
    void r1_justAboveHalf_roundsUp() {
        assertEquals(2, newCalc().costPerPourCents(1501, 1000, 1));
    }

    @Test
    @DisplayName("R1 rounding: exact half with even integer part rounds up (not half-even): 2.5 -> 3")
    void r1_exactHalf_evenIntegerPart_roundsUpNotHalfEven() {
        assertEquals(3, newCalc().costPerPourCents(5, 4, 2));
    }

    @Test
    @DisplayName("R1 rounding: 0.5 rounds up to 1 (not truncated, not half-even)")
    void r1_zeroPointFive_roundsUpToOne() {
        assertEquals(1, newCalc().costPerPourCents(1, 4, 2));
    }

    @Test
    @DisplayName("R1 rounding: fraction below half rounds down: 3.333 -> 3")
    void r1_fractionBelowHalf_roundsDown() {
        assertEquals(3, newCalc().costPerPourCents(1000, 300, 1));
    }

    @Test
    @DisplayName("R1 rounding: fraction above half rounds up (not truncated): 42.857 -> 43")
    void r1_fractionAboveHalf_roundsUpNotTruncated() {
        assertEquals(43, newCalc().costPerPourCents(1000, 700, 30));
    }

    @Test
    @DisplayName("R1 rounding: result below half a cent rounds to 0: 0.333 -> 0")
    void r1_resultBelowHalfCent_roundsToZero() {
        assertEquals(0, newCalc().costPerPourCents(1, 3, 1));
    }

    @ParameterizedTest(name = "R1: ({0}, {1}, {2}) -> {3}")
    @CsvSource({
            "3499, 750, 45, 210",   // 209.94
            "1500, 1000, 1, 2",     // 1.5
            "1499, 1000, 1, 1",     // 1.499
            "1501, 1000, 1, 2",     // 1.501
            "5, 4, 2, 3",           // 2.5
            "3, 4, 2, 2",           // 1.5
            "1, 2, 1, 1",           // 0.5
            "1000, 300, 1, 3",      // 3.333
            "1000, 700, 30, 43",    // 42.857
            "1000, 750, 30, 40",    // 40.0
            "100, 3, 2, 67"         // 66.67
    })
    void r1_handComputedTable(int cost, int bottle, int pour, int expected) {
        assertEquals(expected, newCalc().costPerPourCents(cost, bottle, pour));
    }

    // ---------------------------------------------------------------
    // R2 - pour equal to whole bottle
    // ---------------------------------------------------------------

    @Test
    @DisplayName("R2: pour equal to bottle returns bottle cost (3499, 750, 750) -> 3499")
    void r2_pourEqualsBottle_returnsBottleCost() {
        assertEquals(3499, newCalc().costPerPourCents(3499, 750, 750));
    }

    @Test
    @DisplayName("R2: smallest whole-bottle pour (1, 1, 1) -> 1")
    void r2_minimalValues_wholeBottle_returnsCost() {
        assertEquals(1, newCalc().costPerPourCents(1, 1, 1));
    }

    @Test
    @DisplayName("R2/R4 boundary: pour one ml below bottle is allowed (750, 750, 749) -> 749")
    void r2_pourOneBelowBottle_allowed() {
        assertEquals(749, newCalc().costPerPourCents(750, 750, 749));
    }

    // ---------------------------------------------------------------
    // R3 - all arguments must be > 0
    // ---------------------------------------------------------------

    @Test
    @DisplayName("R3: bottleCostCents = 0 throws")
    void r3_zeroBottleCost_throws() {
        assertThrows(IllegalArgumentException.class,
                () -> newCalc().costPerPourCents(0, 750, 45));
    }

    @Test
    @DisplayName("R3: bottleCostCents = -1 throws")
    void r3_negativeBottleCost_throws() {
        assertThrows(IllegalArgumentException.class,
                () -> newCalc().costPerPourCents(-1, 750, 45));
    }

    @Test
    @DisplayName("R3 boundary: bottleCostCents = 1 is valid: (1, 750, 45) -> 0.06 -> 0")
    void r3_bottleCostOne_valid() {
        assertEquals(0, newCalc().costPerPourCents(1, 750, 45));
    }

    @Test
    @DisplayName("R3: bottleMl = 0 throws")
    void r3_zeroBottleMl_throws() {
        assertThrows(IllegalArgumentException.class,
                () -> newCalc().costPerPourCents(3499, 0, 45));
    }

    @Test
    @DisplayName("R3: bottleMl = -1 throws")
    void r3_negativeBottleMl_throws() {
        assertThrows(IllegalArgumentException.class,
                () -> newCalc().costPerPourCents(3499, -1, 45));
    }

    @Test
    @DisplayName("R3: bottleMl = 0 with pourMl = 0 throws")
    void r3_zeroBottleAndZeroPour_throws() {
        assertThrows(IllegalArgumentException.class,
                () -> newCalc().costPerPourCents(3499, 0, 0));
    }

    @Test
    @DisplayName("R3: pourMl = 0 throws")
    void r3_zeroPourMl_throws() {
        assertThrows(IllegalArgumentException.class,
                () -> newCalc().costPerPourCents(3499, 750, 0));
    }

    @Test
    @DisplayName("R3: pourMl = -1 throws")
    void r3_negativePourMl_throws() {
        assertThrows(IllegalArgumentException.class,
                () -> newCalc().costPerPourCents(3499, 750, -1));
    }

    @Test
    @DisplayName("R3 boundary: pourMl = 1 is valid: (750, 750, 1) -> 1")
    void r3_pourOne_valid() {
        assertEquals(1, newCalc().costPerPourCents(750, 750, 1));
    }

    @ParameterizedTest(name = "R3: bottleCostCents = {0} throws")
    @ValueSource(ints = {0, -1, -3499, Integer.MIN_VALUE})
    void r3_nonPositiveBottleCost_throws(int cost) {
        assertThrows(IllegalArgumentException.class,
                () -> newCalc().costPerPourCents(cost, 750, 45));
    }

    @ParameterizedTest(name = "R3: bottleMl = {0} throws")
    @ValueSource(ints = {0, -1, -750, Integer.MIN_VALUE})
    void r3_nonPositiveBottleMl_throws(int bottle) {
        assertThrows(IllegalArgumentException.class,
                () -> newCalc().costPerPourCents(3499, bottle, 45));
    }

    @ParameterizedTest(name = "R3: pourMl = {0} throws")
    @ValueSource(ints = {0, -1, -45, Integer.MIN_VALUE})
    void r3_nonPositivePourMl_throws(int pour) {
        assertThrows(IllegalArgumentException.class,
                () -> newCalc().costPerPourCents(3499, 750, pour));
    }

    @Test
    @DisplayName("R3: all arguments zero throws")
    void r3_allZero_throws() {
        assertThrows(IllegalArgumentException.class,
                () -> newCalc().costPerPourCents(0, 0, 0));
    }

    // ---------------------------------------------------------------
    // R4 - pour larger than bottle
    // ---------------------------------------------------------------

    @Test
    @DisplayName("R4 boundary: pour one ml above bottle throws (1000, 750, 751)")
    void r4_pourOneAboveBottle_throws() {
        assertThrows(IllegalArgumentException.class,
                () -> newCalc().costPerPourCents(1000, 750, 751));
    }

    @Test
    @DisplayName("R4: pour much larger than bottle throws (3499, 750, 1500)")
    void r4_pourMuchLargerThanBottle_throws() {
        assertThrows(IllegalArgumentException.class,
                () -> newCalc().costPerPourCents(3499, 750, 1500));
    }

    @Test
    @DisplayName("R4: smallest bottle with pour 2 throws (100, 1, 2)")
    void r4_smallestBottle_pourTwo_throws() {
        assertThrows(IllegalArgumentException.class,
                () -> newCalc().costPerPourCents(100, 1, 2));
    }

    // ---------------------------------------------------------------
    // Repeated use (the calculator should not be affected by a rejected call)
    // ---------------------------------------------------------------

    @Test
    @DisplayName("R1/R4: same instance still computes correctly after a rejected call")
    void sameInstance_worksAfterRejectedCall() {
        PourCostCalculator calc = newCalc();
        assertEquals(210, calc.costPerPourCents(3499, 750, 45));
        assertThrows(IllegalArgumentException.class,
                () -> calc.costPerPourCents(3499, 750, 751));
        assertEquals(210, calc.costPerPourCents(3499, 750, 45));
        assertEquals(3499, calc.costPerPourCents(3499, 750, 750));
    }
}
```
