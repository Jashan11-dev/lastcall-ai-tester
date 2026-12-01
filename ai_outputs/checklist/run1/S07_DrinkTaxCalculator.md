I worked out every expected value below by hand from the specification. The tax amounts are GST = 5% of the subtotal and PST = 10% of the subtotal. Each tax is rounded separately to the nearest cent, and exact halves round up.

Points about how the tests were chosen:
- **R3 (separate rounding):** subtotals 875 and 15 give a different answer if the two taxes are added first and rounded once. For 875 that gives 1006 instead of 1007, and for 15 it gives 17 instead of 18. These tests catch an implementation that rounds the combined 15% instead of each tax.
- **Rounding direction:** some inputs give an exact half (10 → GST 0.5, 5 → PST 0.5, 30 → GST 1.5). Others land just below a half (9 → GST 0.45, 29 → GST 1.45, 24 → PST 2.4) or just above one (11 → GST 0.55, 31 → GST 1.55, 26 → PST 2.6).
- **Boundaries:** 0 is the valid limit. 1 is one step inside it and -1 is one step outside it, and the outside values are tested with both values of `alcoholic`.
- **Not tested:** the specification says nothing about overflow or a maximum subtotal, so I left out `Integer.MAX_VALUE`. Instead there is one large value that cannot overflow.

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
    // R1: GST is 5% of the subtotal and applies to every item
    // ---------------------------------------------------------------

    @Test
    @DisplayName("R1: non-alcoholic 100 -> GST 5, total 105")
    void r1_gstAppliedToNonAlcoholicItem() {
        assertEquals(105, calc.totalCents(100, false));
    }

    @Test
    @DisplayName("R1: non-alcoholic 1000 -> GST 50, total 1050")
    void r1_gstFivePercentOfLargerSubtotal() {
        assertEquals(1050, calc.totalCents(1000, false));
    }

    @Test
    @DisplayName("R1: GST also applies to alcoholic items (100 -> 5 + 10 = 115)")
    void r1_gstAlsoAppliedToAlcoholicItem() {
        assertEquals(115, calc.totalCents(100, true));
    }

    // ---------------------------------------------------------------
    // R2: PST is 10% and applies only when alcoholic is true
    // ---------------------------------------------------------------

    @Test
    @DisplayName("R2: alcoholic 1000 -> GST 50 + PST 100, total 1150")
    void r2_pstAppliedWhenAlcoholic() {
        assertEquals(1150, calc.totalCents(1000, true));
    }

    @Test
    @DisplayName("R2: non-alcoholic 1000 has no PST (total 1050, not 1150)")
    void r2_noPstWhenNotAlcoholic() {
        assertEquals(1050, calc.totalCents(1000, false));
    }

    @Test
    @DisplayName("R2: alcoholic and non-alcoholic differ by exactly PST (200 -> 230 vs 210)")
    void r2_differenceBetweenFlagsIsPst() {
        assertEquals(20, calc.totalCents(200, true) - calc.totalCents(200, false));
    }

    // ---------------------------------------------------------------
    // R3: each tax rounded separately, half up (spec example)
    // ---------------------------------------------------------------

    @Test
    @DisplayName("R3 spec example: alcoholic 875 -> GST 44 + PST 88 = 1007")
    void r3_specExampleAlcoholic875() {
        assertEquals(1007, calc.totalCents(875, true));
    }

    @Test
    @DisplayName("R3: non-alcoholic 875 -> GST 43.75 -> 44, total 919")
    void r3_nonAlcoholic875() {
        assertEquals(919, calc.totalCents(875, false));
    }

    @Test
    @DisplayName("R3: alcoholic 15 rounds separately: GST 0.75->1, PST 1.5->2, total 18 (combined would be 17)")
    void r3_separateRoundingDiffersFromCombined() {
        assertEquals(18, calc.totalCents(15, true));
    }

    // GST exact half rounds up
    @Test
    @DisplayName("R3: GST exact half 0.5 rounds up (10 non-alcoholic -> 11)")
    void r3_gstExactHalfRoundsUp_10() {
        assertEquals(11, calc.totalCents(10, false));
    }

    @Test
    @DisplayName("R3: GST exact half 1.5 rounds up (30 non-alcoholic -> 32)")
    void r3_gstExactHalfRoundsUp_30() {
        assertEquals(32, calc.totalCents(30, false));
    }

    // GST just below / just above half
    @Test
    @DisplayName("R3: GST 0.45 rounds down (9 non-alcoholic -> 9)")
    void r3_gstJustBelowHalfRoundsDown_9() {
        assertEquals(9, calc.totalCents(9, false));
    }

    @Test
    @DisplayName("R3: GST 0.55 rounds up (11 non-alcoholic -> 12)")
    void r3_gstJustAboveHalfRoundsUp_11() {
        assertEquals(12, calc.totalCents(11, false));
    }

    @Test
    @DisplayName("R3: GST 1.45 rounds down (29 non-alcoholic -> 30)")
    void r3_gstJustBelowHalfRoundsDown_29() {
        assertEquals(30, calc.totalCents(29, false));
    }

    @Test
    @DisplayName("R3: GST 1.55 rounds up (31 non-alcoholic -> 33)")
    void r3_gstJustAboveHalfRoundsUp_31() {
        assertEquals(33, calc.totalCents(31, false));
    }

    @Test
    @DisplayName("R3: GST 0.25 rounds down (5 non-alcoholic -> 5)")
    void r3_gstQuarterRoundsDown() {
        assertEquals(5, calc.totalCents(5, false));
    }

    // PST exact half rounds up
    @Test
    @DisplayName("R3: PST exact half 0.5 rounds up (5 alcoholic: GST 0.25->0, PST 0.5->1, total 6)")
    void r3_pstExactHalfRoundsUp_5() {
        assertEquals(6, calc.totalCents(5, true));
    }

    @Test
    @DisplayName("R3: PST exact half 2.5 rounds up (25 alcoholic: GST 1.25->1, PST 2.5->3, total 29)")
    void r3_pstExactHalfRoundsUp_25() {
        assertEquals(29, calc.totalCents(25, true));
    }

    // PST just below / just above half
    @Test
    @DisplayName("R3: PST 0.4 rounds down (4 alcoholic: 0 + 0, total 4)")
    void r3_pstJustBelowHalfRoundsDown_4() {
        assertEquals(4, calc.totalCents(4, true));
    }

    @Test
    @DisplayName("R3: PST 0.6 rounds up (6 alcoholic: GST 0.3->0, PST 0.6->1, total 7)")
    void r3_pstJustAboveHalfRoundsUp_6() {
        assertEquals(7, calc.totalCents(6, true));
    }

    @Test
    @DisplayName("R3: PST 2.4 rounds down (24 alcoholic: GST 1.2->1, PST 2.4->2, total 27)")
    void r3_pstJustBelowHalfRoundsDown_24() {
        assertEquals(27, calc.totalCents(24, true));
    }

    @Test
    @DisplayName("R3: PST 2.6 rounds up (26 alcoholic: GST 1.3->1, PST 2.6->3, total 30)")
    void r3_pstJustAboveHalfRoundsUp_26() {
        assertEquals(30, calc.totalCents(26, true));
    }

    @Test
    @DisplayName("R3: both taxes exact half-ups combined (10 alcoholic: GST 0.5->1, PST 1, total 12)")
    void r3_gstHalfWithWholePst_10() {
        assertEquals(12, calc.totalCents(10, true));
    }

    @Test
    @DisplayName("R3: alcoholic 9: GST 0.45->0, PST 0.9->1, total 10")
    void r3_alcoholic9() {
        assertEquals(10, calc.totalCents(9, true));
    }

    @Test
    @DisplayName("R3: alcoholic 11: GST 0.55->1, PST 1.1->1, total 13")
    void r3_alcoholic11() {
        assertEquals(13, calc.totalCents(11, true));
    }

    @ParameterizedTest(name = "R3 table: subtotal={0}, alcoholic={1} -> {2}")
    @CsvSource({
            "1, false, 1",
            "1, true, 1",
            "15, false, 16",
            "29, true, 33",
            "30, true, 35",
            "31, true, 36",
            "875, true, 1007",
            "875, false, 919"
    })
    void r3_roundingTable(int subtotal, boolean alcoholic, int expected) {
        assertEquals(expected, calc.totalCents(subtotal, alcoholic));
    }

    // ---------------------------------------------------------------
    // R4: returns subtotal + GST + PST; zero returns zero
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
    @DisplayName("R4: subtotal 1 (just above 0) non-alcoholic -> taxes round to 0, total 1")
    void r4_oneCentNonAlcoholic() {
        assertEquals(1, calc.totalCents(1, false));
    }

    @Test
    @DisplayName("R4: subtotal 1 (just above 0) alcoholic -> GST 0.05->0, PST 0.1->0, total 1")
    void r4_oneCentAlcoholic() {
        assertEquals(1, calc.totalCents(1, true));
    }

    @Test
    @DisplayName("R4: total includes subtotal plus both taxes (2000 alcoholic -> 2000 + 100 + 200 = 2300)")
    void r4_totalIsSubtotalPlusBothTaxes() {
        assertEquals(2300, calc.totalCents(2000, true));
    }

    @Test
    @DisplayName("R4: large subtotal 1,000,000 alcoholic -> 1,150,000")
    void r4_largeSubtotalAlcoholic() {
        assertEquals(1_150_000, calc.totalCents(1_000_000, true));
    }

    @Test
    @DisplayName("R4: large subtotal 1,000,000 non-alcoholic -> 1,050,000")
    void r4_largeSubtotalNonAlcoholic() {
        assertEquals(1_050_000, calc.totalCents(1_000_000, false));
    }

    @Test
    @DisplayName("R4: repeated calls give the same result (no hidden state)")
    void r4_repeatedCallsAreIndependent() {
        assertEquals(1007, calc.totalCents(875, true));
        assertEquals(919, calc.totalCents(875, false));
        assertEquals(1007, calc.totalCents(875, true));
    }

    @Test
    @DisplayName("R4/R5: a rejected call does not affect later results")
    void r4_rejectedCallDoesNotAffectLaterResult() {
        assertThrows(IllegalArgumentException.class, () -> calc.totalCents(-1, true));
        assertEquals(1007, calc.totalCents(875, true));
    }

    // ---------------------------------------------------------------
    // R5: negative subtotal throws IllegalArgumentException
    // ---------------------------------------------------------------

    @Test
    @DisplayName("R5: -1 (just below 0) non-alcoholic throws IllegalArgumentException")
    void r5_minusOneNonAlcoholicThrows() {
        assertThrows(IllegalArgumentException.class, () -> calc.totalCents(-1, false));
    }

    @Test
    @DisplayName("R5: -1 (just below 0) alcoholic throws IllegalArgumentException")
    void r5_minusOneAlcoholicThrows() {
        assertThrows(IllegalArgumentException.class, () -> calc.totalCents(-1, true));
    }

    @Test
    @DisplayName("R5: Integer.MIN_VALUE throws IllegalArgumentException")
    void r5_minValueThrows() {
        assertThrows(IllegalArgumentException.class, () -> calc.totalCents(Integer.MIN_VALUE, true));
    }

    @ParameterizedTest(name = "R5: subtotal {0} throws for both flags")
    @ValueSource(ints = {-1, -10, -875, -100000})
    void r5_negativeSubtotalsThrowForBothFlags(int subtotal) {
        assertThrows(IllegalArgumentException.class, () -> calc.totalCents(subtotal, false));
        assertThrows(IllegalArgumentException.class, () -> calc.totalCents(subtotal, true));
    }
}
```
