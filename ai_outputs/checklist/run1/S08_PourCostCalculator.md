Here is a JUnit 5 test class for `PourCostCalculatorImpl`. I worked out every expected value by hand from the specification.

Checklist coverage:
- **Requirements:** each of R1 to R4 has its own tests, and the requirement ID is in each method name.
- **Examples:** (3499, 750, 45) → 210 is asserted exactly.
- **Boundaries:** each argument is tested at 0 (invalid), -1 (invalid) and 1 (valid). `pourMl` is tested at `bottleMl - 1`, `bottleMl` and `bottleMl + 1`.
- **Invalid input:** every invalid case uses `assertThrows(IllegalArgumentException.class, ...)`.
- **Special values:** zero, minimum (1) and `Integer.MIN_VALUE` / `Integer.MAX_VALUE` cases.
- **Rounding:** exact halves (0.5, 1.5, 2.5), and values just below and just above .5 (0.499, 0.501). The 2.5 → 3 case tells round-half-up apart from banker's rounding.
- **Arithmetic order:** some inputs give the wrong answer if the code divides before multiplying. Others overflow `int` if the product is not computed in a wider type.
- **State:** the class has no stated state. One test checks that repeated calls and a rejected call do not affect later results.

```java
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

class PourCostCalculatorTest {

    private PourCostCalculatorImpl calc;

    @BeforeEach
    void setUp() {
        calc = new PourCostCalculatorImpl();
    }

    // ---------------------------------------------------------------
    // R1: bottleCostCents * pourMl / bottleMl, rounded half up
    // ---------------------------------------------------------------

    @Test
    @DisplayName("R1 spec example: (3499, 750, 45) -> 209.94 -> 210")
    void r1_specExample_3499_750_45_returns210() {
        assertEquals(210, calc.costPerPourCents(3499, 750, 45));
    }

    @Test
    @DisplayName("R1 exact division needs no rounding: 3000 * 30 / 750 = 120")
    void r1_exactDivision_returnsExactValue() {
        assertEquals(120, calc.costPerPourCents(3000, 750, 30));
    }

    @Test
    @DisplayName("R1 exact half 0.5 rounds up to 1")
    void r1_exactHalfPointFive_roundsUpTo1() {
        // 1 * 1 / 2 = 0.5 -> 1
        assertEquals(1, calc.costPerPourCents(1, 2, 1));
    }

    @Test
    @DisplayName("R1 exact half 1.5 rounds up to 2")
    void r1_exactHalfOnePointFive_roundsUpTo2() {
        // 3 * 1 / 2 = 1.5 -> 2
        assertEquals(2, calc.costPerPourCents(3, 2, 1));
    }

    @Test
    @DisplayName("R1 exact half 2.5 rounds up to 3 (not banker's rounding to 2)")
    void r1_exactHalfTwoPointFive_roundsUpTo3() {
        // 5 * 1 / 2 = 2.5 -> 3
        assertEquals(3, calc.costPerPourCents(5, 2, 1));
    }

    @Test
    @DisplayName("R1 exact half with larger numbers: 500 * 1 / 1000 = 0.5 -> 1")
    void r1_exactHalfLargerNumbers_roundsUp() {
        assertEquals(1, calc.costPerPourCents(500, 1000, 1));
    }

    @Test
    @DisplayName("R1 just below half: 0.499 rounds down to 0")
    void r1_justBelowHalf_roundsDown() {
        // 499 * 1 / 1000 = 0.499 -> 0
        assertEquals(0, calc.costPerPourCents(499, 1000, 1));
    }

    @Test
    @DisplayName("R1 just above half: 0.501 rounds up to 1")
    void r1_justAboveHalf_roundsUp() {
        // 501 * 1 / 1000 = 0.501 -> 1
        assertEquals(1, calc.costPerPourCents(501, 1000, 1));
    }

    @Test
    @DisplayName("R1 fraction below half rounds down: 1/3 -> 0")
    void r1_oneThird_roundsDownTo0() {
        assertEquals(0, calc.costPerPourCents(1, 3, 1));
    }

    @Test
    @DisplayName("R1 fraction above half rounds up: 2/3 -> 1")
    void r1_twoThirds_roundsUpTo1() {
        assertEquals(1, calc.costPerPourCents(2, 3, 1));
    }

    @Test
    @DisplayName("R1 truncation would be wrong: 100 * 2 / 3 = 66.67 -> 67")
    void r1_sixtySixPointSixSeven_roundsUpTo67() {
        assertEquals(67, calc.costPerPourCents(100, 3, 2));
    }

    @Test
    @DisplayName("R1 no divide-before-multiply: 1000 * 45 / 750 = 60 (not 45)")
    void r1_multiplyBeforeDivide_costDividedFirstWouldGiveWrongAnswer() {
        // (1000 / 750) * 45 with integer division = 1 * 45 = 45, which is wrong
        assertEquals(60, calc.costPerPourCents(1000, 750, 45));
    }

    @Test
    @DisplayName("R1 no divide-before-multiply: 3499 * 45 / 750 must not become 0 via 45/750")
    void r1_multiplyBeforeDivide_pourRatioDividedFirstWouldGiveZero() {
        // 45 / 750 in integer division = 0, so the answer would wrongly be 0
        assertEquals(1400, calc.costPerPourCents(70000, 750, 15));
    }

    @Test
    @DisplayName("R1 product larger than int does not overflow: 1,000,000 * 500,000 / 1,000,000 = 500,000")
    void r1_largeProduct_doesNotOverflow() {
        assertEquals(500_000, calc.costPerPourCents(1_000_000, 1_000_000, 500_000));
    }

    @Test
    @DisplayName("R1 MAX_VALUE cost with half bottle: MAX * 2 / 4 = 1073741823.5 -> 1073741824")
    void r1_maxCostHalfBottle_roundsHalfUpWithoutOverflow() {
        // 2147483647 * 2 / 4 = 1073741823.5 -> 1073741824
        assertEquals(1_073_741_824, calc.costPerPourCents(Integer.MAX_VALUE, 4, 2));
    }

    @Test
    @DisplayName("R1 smallest valid inputs with pour smaller than bottle: 1 * 1 / 1000 = 0.001 -> 0")
    void r1_tinyResult_roundsDownToZero() {
        assertEquals(0, calc.costPerPourCents(1, 1000, 1));
    }

    @ParameterizedTest(name = "R1 ({0}, {1}, {2}) -> {3}")
    @CsvSource({
            "3499, 750, 45, 210",   // 209.94
            "2500, 750, 30, 100",   // 100.0
            "1999, 1000, 25, 50",   // 49.975 -> 50
            "1998, 1000, 25, 50",   // 49.95 -> 50
            "1997, 1000, 25, 50",   // 49.925 -> 50
            "1980, 1000, 25, 50",   // 49.5 -> 50 (exact half)
            "1979, 1000, 25, 49",   // 49.475 -> 49
            "4500, 1750, 44, 113"   // 113.142857... -> 113
    })
    void r1_variousValues_roundedHalfUp(int cost, int bottleMl, int pourMl, int expected) {
        assertEquals(expected, calc.costPerPourCents(cost, bottleMl, pourMl));
    }

    // ---------------------------------------------------------------
    // R2: pour equal to whole bottle returns bottle cost
    // ---------------------------------------------------------------

    @Test
    @DisplayName("R2 pour equals whole bottle returns bottle cost")
    void r2_pourEqualsBottle_returnsBottleCost() {
        assertEquals(3499, calc.costPerPourCents(3499, 750, 750));
    }

    @Test
    @DisplayName("R2 all ones: whole 1 ml bottle costing 1 cent returns 1")
    void r2_allOnes_returnsOne() {
        assertEquals(1, calc.costPerPourCents(1, 1, 1));
    }

    @Test
    @DisplayName("R2 whole bottle at Integer.MAX_VALUE for every argument returns MAX_VALUE")
    void r2_allMaxValues_returnsMaxValue() {
        assertEquals(Integer.MAX_VALUE,
                calc.costPerPourCents(Integer.MAX_VALUE, Integer.MAX_VALUE, Integer.MAX_VALUE));
    }

    @Test
    @DisplayName("R2 whole bottle with large cost and volume returns bottle cost (no overflow)")
    void r2_largeWholeBottle_returnsBottleCost() {
        assertEquals(1_000_000, calc.costPerPourCents(1_000_000, 1_000_000, 1_000_000));
    }

    @Test
    @DisplayName("R2/R4 boundary: pour one ml less than bottle is allowed: 750 * 749 / 750 = 749")
    void r2_r4_pourOneLessThanBottle_isAllowed() {
        assertEquals(749, calc.costPerPourCents(750, 750, 749));
    }

    // ---------------------------------------------------------------
    // R3: all arguments must be > 0
    // ---------------------------------------------------------------

    @Test
    @DisplayName("R3 bottleCostCents = 0 throws IllegalArgumentException")
    void r3_zeroBottleCost_throws() {
        assertThrows(IllegalArgumentException.class, () -> calc.costPerPourCents(0, 750, 45));
    }

    @Test
    @DisplayName("R3 bottleCostCents = -1 throws IllegalArgumentException")
    void r3_negativeBottleCost_throws() {
        assertThrows(IllegalArgumentException.class, () -> calc.costPerPourCents(-1, 750, 45));
    }

    @Test
    @DisplayName("R3 bottleCostCents = Integer.MIN_VALUE throws IllegalArgumentException")
    void r3_minValueBottleCost_throws() {
        assertThrows(IllegalArgumentException.class,
                () -> calc.costPerPourCents(Integer.MIN_VALUE, 750, 45));
    }

    @Test
    @DisplayName("R3 bottleCostCents = 1 (just inside) is allowed")
    void r3_bottleCostOne_isAllowed() {
        // 1 * 750 / 750 = 1
        assertEquals(1, calc.costPerPourCents(1, 750, 750));
    }

    @Test
    @DisplayName("R3 bottleMl = 0 throws IllegalArgumentException")
    void r3_zeroBottleMl_throws() {
        assertThrows(IllegalArgumentException.class, () -> calc.costPerPourCents(3499, 0, 45));
    }

    @Test
    @DisplayName("R3 bottleMl = -1 throws IllegalArgumentException")
    void r3_negativeBottleMl_throws() {
        assertThrows(IllegalArgumentException.class, () -> calc.costPerPourCents(3499, -1, 45));
    }

    @Test
    @DisplayName("R3 bottleMl = Integer.MIN_VALUE throws IllegalArgumentException")
    void r3_minValueBottleMl_throws() {
        assertThrows(IllegalArgumentException.class,
                () -> calc.costPerPourCents(3499, Integer.MIN_VALUE, 45));
    }

    @Test
    @DisplayName("R3 bottleMl = 1 (just inside) is allowed with pour 1")
    void r3_bottleMlOne_isAllowed() {
        // 3499 * 1 / 1 = 3499
        assertEquals(3499, calc.costPerPourCents(3499, 1, 1));
    }

    @Test
    @DisplayName("R3 pourMl = 0 throws IllegalArgumentException")
    void r3_zeroPourMl_throws() {
        assertThrows(IllegalArgumentException.class, () -> calc.costPerPourCents(3499, 750, 0));
    }

    @Test
    @DisplayName("R3 pourMl = -1 throws IllegalArgumentException")
    void r3_negativePourMl_throws() {
        assertThrows(IllegalArgumentException.class, () -> calc.costPerPourCents(3499, 750, -1));
    }

    @Test
    @DisplayName("R3 pourMl = Integer.MIN_VALUE throws IllegalArgumentException")
    void r3_minValuePourMl_throws() {
        assertThrows(IllegalArgumentException.class,
                () -> calc.costPerPourCents(3499, 750, Integer.MIN_VALUE));
    }

    @Test
    @DisplayName("R3 pourMl = 1 (just inside) is allowed: 3499 * 1 / 750 = 4.665 -> 5")
    void r3_pourMlOne_isAllowed() {
        assertEquals(5, calc.costPerPourCents(3499, 750, 1));
    }

    @Test
    @DisplayName("R3 all three arguments zero throws IllegalArgumentException")
    void r3_allZero_throws() {
        assertThrows(IllegalArgumentException.class, () -> calc.costPerPourCents(0, 0, 0));
    }

    @Test
    @DisplayName("R3 all three arguments negative throws IllegalArgumentException")
    void r3_allNegative_throws() {
        assertThrows(IllegalArgumentException.class, () -> calc.costPerPourCents(-5, -750, -45));
    }

    @Test
    @DisplayName("R3 negative bottleMl and negative pour (pour < bottle numerically) still throws")
    void r3_negativeBottleAndPour_throws() {
        // -750 < -45 so R4 alone would not trigger; R3 must
        assertThrows(IllegalArgumentException.class, () -> calc.costPerPourCents(3499, -45, -750));
    }

    // ---------------------------------------------------------------
    // R4: pourMl > bottleMl throws
    // ---------------------------------------------------------------

    @Test
    @DisplayName("R4 pour one ml more than bottle throws IllegalArgumentException")
    void r4_pourOneMoreThanBottle_throws() {
        assertThrows(IllegalArgumentException.class, () -> calc.costPerPourCents(3499, 750, 751));
    }

    @Test
    @DisplayName("R4 pour much larger than bottle throws IllegalArgumentException")
    void r4_pourMuchLargerThanBottle_throws() {
        assertThrows(IllegalArgumentException.class, () -> calc.costPerPourCents(3499, 750, 1500));
    }

    @Test
    @DisplayName("R4 bottle of 1 ml with pour of 2 ml throws IllegalArgumentException")
    void r4_smallestBottleWithLargerPour_throws() {
        assertThrows(IllegalArgumentException.class, () -> calc.costPerPourCents(100, 1, 2));
    }

    @Test
    @DisplayName("R4 pour Integer.MAX_VALUE with bottle MAX_VALUE - 1 throws IllegalArgumentException")
    void r4_maxPourExceedsBottle_throws() {
        assertThrows(IllegalArgumentException.class,
                () -> calc.costPerPourCents(100, Integer.MAX_VALUE - 1, Integer.MAX_VALUE));
    }

    @Test
    @DisplayName("R4 pour equal to bottle is not rejected (boundary)")
    void r4_pourEqualToBottle_doesNotThrow() {
        assertEquals(2000, calc.costPerPourCents(2000, 1000, 1000));
    }

    // ---------------------------------------------------------------
    // Sequences: no hidden state between calls
    // ---------------------------------------------------------------

    @Test
    @DisplayName("R1/R3 a rejected call does not affect later results on the same instance")
    void sequence_rejectedCallDoesNotAffectLaterCalls() {
        assertEquals(210, calc.costPerPourCents(3499, 750, 45));
        assertThrows(IllegalArgumentException.class, () -> calc.costPerPourCents(3499, 750, 0));
        assertEquals(210, calc.costPerPourCents(3499, 750, 45));
        assertThrows(IllegalArgumentException.class, () -> calc.costPerPourCents(3499, 750, 751));
        assertEquals(3499, calc.costPerPourCents(3499, 750, 750));
    }
}
```
