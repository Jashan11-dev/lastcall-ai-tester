I worked out every expected value by hand from the specification before writing the tests. GST = 5% of the subtotal and PST = 10% (alcoholic only). Each one is rounded on its own to the nearest cent, with exact halves rounding up.

Hand-calculated values used below:

| Subtotal | Alcoholic | GST (exact → rounded) | PST (exact → rounded) | Total |
|---|---|---|---|---|
| 875 | true | 43.75 → 44 | 87.5 → 88 | 1007 (spec example) |
| 875 | false | 43.75 → 44 | — | 919 |
| 100 | false | 5 → 5 | — | 105 |
| 100 | true | 5 → 5 | 10 → 10 | 115 |
| 0 | either | 0 | 0 | 0 |
| 1 | false | 0.05 → 0 | — | 1 |
| 1 | true | 0.05 → 0 | 0.1 → 0 | 1 |
| 9 | false | 0.45 → 0 | — | 9 |
| 10 | false | 0.5 → 1 | — | 11 |
| 11 | false | 0.55 → 1 | — | 12 |
| 19 | false | 0.95 → 1 | — | 20 |
| 29 | false | 1.45 → 1 | — | 30 |
| 30 | false | 1.5 → 2 | — | 32 |
| 31 | false | 1.55 → 2 | — | 33 |
| 4 | true | 0.2 → 0 | 0.4 → 0 | 4 (combined 15% would give 0.6 → 1 → 5) |
| 5 | true | 0.25 → 0 | 0.5 → 1 | 6 |
| 6 | true | 0.3 → 0 | 0.6 → 1 | 7 |
| 10 | true | 0.5 → 1 | 1 → 1 | 12 |
| 15 | true | 0.75 → 1 | 1.5 → 2 | 18 (combined 15% would give 2.25 → 2 → 17) |
| 25 | true | 1.25 → 1 | 2.5 → 3 | 29 |
| 1,000,000 | true | 50,000 | 100,000 | 1,150,000 |
| 100,000,000 | false | 5,000,000 | — | 105,000,000 |

```java
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;
import org.junit.jupiter.params.provider.ValueSource;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

class DrinkTaxCalculatorTest {

    private DrinkTaxCalculator calc;

    @BeforeEach
    void setUp() {
        calc = new DrinkTaxCalculatorImpl();
    }

    // ---------------------------------------------------------------
    // Spec example (R3)
    // ---------------------------------------------------------------

    @Test
    @DisplayName("R3 spec example: alcoholic 875 -> GST 44 + PST 88 -> 1007")
    void r3_specExample_alcoholic875_returns1007() {
        assertEquals(1007, calc.totalCents(875, true));
    }

    // ---------------------------------------------------------------
    // R1: GST is 5% and applies to every item
    // ---------------------------------------------------------------

    @Test
    @DisplayName("R1: non-alcoholic 100 gets 5% GST only -> 105")
    void r1_nonAlcoholic100_gstOnly() {
        assertEquals(105, calc.totalCents(100, false));
    }

    @Test
    @DisplayName("R1: non-alcoholic 875 still gets GST (43.75 -> 44) -> 919")
    void r1_nonAlcoholic875_gstApplied() {
        assertEquals(919, calc.totalCents(875, false));
    }

    @Test
    @DisplayName("R1: GST applies to alcoholic items too (100 -> 5 GST + 10 PST = 115)")
    void r1_gstAlsoAppliesToAlcoholic() {
        assertEquals(115, calc.totalCents(100, true));
    }

    @Test
    @DisplayName("R1: large non-alcoholic subtotal 100,000,000 -> 105,000,000")
    void r1_largeNonAlcoholicSubtotal() {
        assertEquals(105_000_000, calc.totalCents(100_000_000, false));
    }

    // ---------------------------------------------------------------
    // R2: PST is 10% and applies only when alcoholic
    // ---------------------------------------------------------------

    @Test
    @DisplayName("R2: alcoholic 100 adds 10% PST on top of GST -> 115")
    void r2_alcoholic100_addsPst() {
        assertEquals(115, calc.totalCents(100, true));
    }

    @Test
    @DisplayName("R2: non-alcoholic 100 has no PST -> 105 (not 115)")
    void r2_nonAlcoholic100_noPst() {
        assertEquals(105, calc.totalCents(100, false));
    }

    @Test
    @DisplayName("R2: alcoholic minus non-alcoholic difference equals PST (1000 -> 100)")
    void r2_differenceBetweenFlagsIsPst() {
        int alcoholic = calc.totalCents(1000, true);
        int nonAlcoholic = calc.totalCents(1000, false);
        assertEquals(1150, alcoholic);
        assertEquals(1050, nonAlcoholic);
        assertEquals(100, alcoholic - nonAlcoholic);
    }

    @Test
    @DisplayName("R2: large alcoholic subtotal 1,000,000 -> 1,150,000")
    void r2_largeAlcoholicSubtotal() {
        assertEquals(1_150_000, calc.totalCents(1_000_000, true));
    }

    // ---------------------------------------------------------------
    // R3: each tax rounded separately, half-up
    // ---------------------------------------------------------------

    @Test
    @DisplayName("R3: GST exactly half (10 -> 0.5) rounds up -> 11")
    void r3_gstExactHalfRoundsUp() {
        assertEquals(11, calc.totalCents(10, false));
    }

    @Test
    @DisplayName("R3: GST just below half (9 -> 0.45) rounds down -> 9")
    void r3_gstJustBelowHalfRoundsDown() {
        assertEquals(9, calc.totalCents(9, false));
    }

    @Test
    @DisplayName("R3: GST just above half (11 -> 0.55) rounds up -> 12")
    void r3_gstJustAboveHalfRoundsUp() {
        assertEquals(12, calc.totalCents(11, false));
    }

    @Test
    @DisplayName("R3: GST 1.5 exact half (30) rounds up to 2 -> 32")
    void r3_gstOnePointFiveRoundsUp() {
        assertEquals(32, calc.totalCents(30, false));
    }

    @Test
    @DisplayName("R3: GST 1.45 (29) rounds down to 1 -> 30")
    void r3_gstOnePointFourFiveRoundsDown() {
        assertEquals(30, calc.totalCents(29, false));
    }

    @Test
    @DisplayName("R3: GST 1.55 (31) rounds up to 2 -> 33")
    void r3_gstOnePointFiveFiveRoundsUp() {
        assertEquals(33, calc.totalCents(31, false));
    }

    @Test
    @DisplayName("R3: GST 0.95 (19) rounds up, not truncated -> 20")
    void r3_gstNotTruncated() {
        assertEquals(20, calc.totalCents(19, false));
    }

    @Test
    @DisplayName("R3: tiny subtotal 1 non-alcoholic -> GST 0.05 rounds to 0 -> 1")
    void r3_subtotalOneNonAlcoholic() {
        assertEquals(1, calc.totalCents(1, false));
    }

    @Test
    @DisplayName("R3: tiny subtotal 1 alcoholic -> GST 0, PST 0.1 -> 0 -> 1")
    void r3_subtotalOneAlcoholic() {
        assertEquals(1, calc.totalCents(1, true));
    }

    @Test
    @DisplayName("R3: PST exactly half (5 -> 0.5) rounds up; GST 0.25 -> 0 -> 6")
    void r3_pstExactHalfRoundsUp() {
        assertEquals(6, calc.totalCents(5, true));
    }

    @Test
    @DisplayName("R3: PST just below half (4 -> 0.4) rounds down -> 4")
    void r3_pstJustBelowHalfRoundsDown() {
        assertEquals(4, calc.totalCents(4, true));
    }

    @Test
    @DisplayName("R3: PST just above half (6 -> 0.6) rounds up -> 7")
    void r3_pstJustAboveHalfRoundsUp() {
        assertEquals(7, calc.totalCents(6, true));
    }

    @Test
    @DisplayName("R3: PST 2.5 exact half (25) rounds up to 3; GST 1.25 -> 1 -> 29")
    void r3_pstTwoPointFiveRoundsUp() {
        assertEquals(29, calc.totalCents(25, true));
    }

    @Test
    @DisplayName("R3: both taxes exact half/whole (10 alcoholic -> GST 1, PST 1) -> 12")
    void r3_alcoholicTenBothTaxesRounded() {
        assertEquals(12, calc.totalCents(10, true));
    }

    @Test
    @DisplayName("R3: separate rounding, 4 alcoholic -> 0 + 0 -> 4 (combined 15% would give 5)")
    void r3_separateRoundingLowerThanCombined() {
        assertEquals(4, calc.totalCents(4, true));
    }

    @Test
    @DisplayName("R3: separate rounding, 15 alcoholic -> 1 + 2 -> 18 (combined 15% would give 17)")
    void r3_separateRoundingHigherThanCombined() {
        assertEquals(18, calc.totalCents(15, true));
    }

    @ParameterizedTest(name = "R3 table: subtotal={0}, alcoholic={1} -> {2}")
    @CsvSource({
            "875, true, 1007",
            "875, false, 919",
            "1, false, 1",
            "9, false, 9",
            "10, false, 11",
            "11, false, 12",
            "19, false, 20",
            "29, false, 30",
            "30, false, 32",
            "31, false, 33",
            "4, true, 4",
            "5, true, 6",
            "6, true, 7",
            "10, true, 12",
            "15, true, 18",
            "25, true, 29"
    })
    void r3_handCalculatedTable(int subtotal, boolean alcoholic, int expected) {
        assertEquals(expected, calc.totalCents(subtotal, alcoholic));
    }

    // ---------------------------------------------------------------
    // R4: total = subtotal + GST + PST; zero returns zero
    // ---------------------------------------------------------------

    @Test
    @DisplayName("R4: subtotal 0 non-alcoholic returns 0")
    void r4_zeroNonAlcoholicReturnsZero() {
        assertEquals(0, calc.totalCents(0, false));
    }

    @Test
    @DisplayName("R4: subtotal 0 alcoholic returns 0")
    void r4_zeroAlcoholicReturnsZero() {
        assertEquals(0, calc.totalCents(0, true));
    }

    @Test
    @DisplayName("R4: total includes subtotal plus both taxes (2000 alcoholic -> 2000+100+200 = 2300)")
    void r4_totalIsSubtotalPlusTaxes() {
        assertEquals(2300, calc.totalCents(2000, true));
    }

    @Test
    @DisplayName("R4: repeated calls give the same result (no hidden state)")
    void r4_repeatedCallsConsistent() {
        assertEquals(1007, calc.totalCents(875, true));
        assertEquals(919, calc.totalCents(875, false));
        assertEquals(1007, calc.totalCents(875, true));
    }

    // ---------------------------------------------------------------
    // R5: negative subtotal throws IllegalArgumentException
    // ---------------------------------------------------------------

    @Test
    @DisplayName("R5: subtotal -1 non-alcoholic throws IllegalArgumentException")
    void r5_minusOneNonAlcoholicThrows() {
        assertThrows(IllegalArgumentException.class, () -> calc.totalCents(-1, false));
    }

    @Test
    @DisplayName("R5: subtotal -1 alcoholic throws IllegalArgumentException")
    void r5_minusOneAlcoholicThrows() {
        assertThrows(IllegalArgumentException.class, () -> calc.totalCents(-1, true));
    }

    @ParameterizedTest(name = "R5: negative subtotal {0} throws for both flags")
    @ValueSource(ints = {-1, -10, -875, -1_000_000, Integer.MIN_VALUE})
    void r5_negativeSubtotalsThrow(int subtotal) {
        assertThrows(IllegalArgumentException.class, () -> calc.totalCents(subtotal, false));
        assertThrows(IllegalArgumentException.class, () -> calc.totalCents(subtotal, true));
    }

    @Test
    @DisplayName("R5 boundary: 0 is accepted (does not throw) and returns 0")
    void r5_boundaryZeroAccepted() {
        assertEquals(0, calc.totalCents(0, true));
    }

    @Test
    @DisplayName("R5 boundary: 1 is accepted and returns 1")
    void r5_boundaryOneAccepted() {
        assertEquals(1, calc.totalCents(1, false));
    }

    @Test
    @DisplayName("R5: calculator still works correctly after a rejected negative input")
    void r5_worksAfterRejectedInput() {
        assertThrows(IllegalArgumentException.class, () -> calc.totalCents(-5, true));
        assertEquals(1007, calc.totalCents(875, true));
    }
}
```

Notes:
- Two tests target separate rounding directly. For 4 (alcoholic), separate rounding gives 4 but a single combined 15% rate would give 5. For 15 (alcoholic), separate rounding gives 18 but combined would give 17.
- The spec says nothing about integer overflow, so I kept the large inputs (1,000,000 and 100,000,000) safely inside `int` range and did not test `Integer.MAX_VALUE`.
- The class is stateless, so the "sequence" tests only check that repeated calls, and a call after a rejected input, give the same correct results.
