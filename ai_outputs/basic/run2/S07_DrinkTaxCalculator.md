Here is a JUnit 5 test class for `DrinkTaxCalculatorImpl`, built only from the specification. Every expected value was worked out by hand with exact decimal arithmetic. The tests cover each requirement (R1–R5) and the edge cases where a wrong implementation would fail:

- **Rounding mode (R3):** exact halves for GST (10, 30, 50) and for PST (5, 25). These catch truncation, half-down and banker's (half-even) rounding.
- **Separate vs combined rounding (R3):** subtotals 35 and 875, where rounding 15% as one amount gives a different total from rounding each tax on its own.
- **PST only for alcohol (R2):** the same subtotals are checked with `alcoholic = false`.
- **Zero and negative inputs (R4, R5):** 0, -1 and `Integer.MIN_VALUE`, each with both flag values.

```java
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Nested;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;
import org.junit.jupiter.params.provider.ValueSource;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

class DrinkTaxCalculatorTest {

    private DrinkTaxCalculator calc;

    @BeforeEach
    void setUp() {
        calc = new DrinkTaxCalculatorImpl();
    }

    @Test
    @DisplayName("Implements the DrinkTaxCalculator interface")
    void implementsInterface() {
        assertTrue(new DrinkTaxCalculatorImpl() instanceof DrinkTaxCalculator);
    }

    // ---------------------------------------------------------------
    // R1 - GST 5% on every item
    // ---------------------------------------------------------------
    @Nested
    @DisplayName("R1: GST only (non-alcoholic)")
    class GstOnly {

        @Test
        void simpleRoundNumber() {
            // 100 + 5 = 105
            assertEquals(105, calc.totalCents(100, false));
        }

        @Test
        void tenDollars() {
            // 1000 + 50 = 1050
            assertEquals(1050, calc.totalCents(1000, false));
        }

        @Test
        void specExampleSubtotalNonAlcoholic() {
            // 875: GST 43.75 -> 44; no PST -> 919
            assertEquals(919, calc.totalCents(875, false));
        }

        @ParameterizedTest(name = "non-alcoholic {0} -> {1}")
        @CsvSource({
                "1, 1",       // GST 0.05 -> 0
                "9, 9",       // GST 0.45 -> 0
                "19, 20",     // GST 0.95 -> 1 (catches truncation)
                "20, 21",     // GST 1.00 -> 1
                "99, 104",    // GST 4.95 -> 5
                "199, 209",   // GST 9.95 -> 10
                "250, 263",   // GST 12.5 -> 13 (exact half)
                "1234, 1296", // GST 61.7 -> 62
                "100000, 105000",
                "10000000, 10500000"
        })
        void variousSubtotals(int subtotal, int expected) {
            assertEquals(expected, calc.totalCents(subtotal, false));
        }
    }

    // ---------------------------------------------------------------
    // R2 - PST 10% only for alcohol
    // ---------------------------------------------------------------
    @Nested
    @DisplayName("R2: GST + PST (alcoholic)")
    class GstAndPst {

        @Test
        void simpleRoundNumber() {
            // 100 + 5 + 10 = 115
            assertEquals(115, calc.totalCents(100, true));
        }

        @Test
        void tenDollars() {
            // 1000 + 50 + 100 = 1150
            assertEquals(1150, calc.totalCents(1000, true));
        }

        @ParameterizedTest(name = "alcoholic {0} -> {1}")
        @CsvSource({
                "1, 1",         // GST 0.05 -> 0, PST 0.1 -> 0
                "4, 4",         // GST 0.2 -> 0, PST 0.4 -> 0
                "9, 10",        // GST 0.45 -> 0, PST 0.9 -> 1
                "19, 22",       // GST 0.95 -> 1, PST 1.9 -> 2
                "99, 114",      // GST 4.95 -> 5, PST 9.9 -> 10
                "1234, 1419",   // GST 61.7 -> 62, PST 123.4 -> 123
                "100000, 115000",
                "10000000, 11500000"
        })
        void variousSubtotals(int subtotal, int expected) {
            assertEquals(expected, calc.totalCents(subtotal, true));
        }

        @Test
        void pstNotAppliedWhenNotAlcoholic() {
            int subtotal = 2000;
            // GST 100, PST 200
            assertEquals(2100, calc.totalCents(subtotal, false));
            assertEquals(2300, calc.totalCents(subtotal, true));
            assertEquals(200, calc.totalCents(subtotal, true) - calc.totalCents(subtotal, false));
        }
    }

    // ---------------------------------------------------------------
    // R3 - separate rounding, half-up
    // ---------------------------------------------------------------
    @Nested
    @DisplayName("R3: rounding")
    class Rounding {

        @Test
        @DisplayName("Spec example: alcoholic 875 -> 1007")
        void specExample() {
            // GST 43.75 -> 44, PST 87.5 -> 88, total 875 + 44 + 88 = 1007
            assertEquals(1007, calc.totalCents(875, true));
        }

        @ParameterizedTest(name = "GST exact half: {0} non-alcoholic -> {1}")
        @CsvSource({
                "10, 11", // GST 0.5 -> 1 (half-even would give 0)
                "30, 32", // GST 1.5 -> 2
                "50, 53", // GST 2.5 -> 3 (half-even would give 2)
                "70, 74", // GST 3.5 -> 4
                "90, 95"  // GST 4.5 -> 5 (half-even would give 4)
        })
        void gstExactHalfRoundsUp(int subtotal, int expected) {
            assertEquals(expected, calc.totalCents(subtotal, false));
        }

        @Test
        @DisplayName("PST exact half rounds up: alcoholic 5 -> 6")
        void pstExactHalfSmall() {
            // GST 0.25 -> 0, PST 0.5 -> 1 -> 6
            assertEquals(6, calc.totalCents(5, true));
        }

        @Test
        @DisplayName("PST exact half rounds up (not half-even): alcoholic 25 -> 29")
        void pstExactHalfEvenTrap() {
            // GST 1.25 -> 1, PST 2.5 -> 3 (half-even would give 2) -> 29
            assertEquals(29, calc.totalCents(25, true));
        }

        @Test
        @DisplayName("Both taxes exact halves: alcoholic 50 -> 58")
        void bothHalves() {
            // GST 2.5 -> 3, PST 5.0 -> 5 -> 58
            assertEquals(58, calc.totalCents(50, true));
        }

        @Test
        @DisplayName("Alcoholic 15: GST 0.75 -> 1, PST 1.5 -> 2 -> 18")
        void fifteen() {
            assertEquals(18, calc.totalCents(15, true));
        }

        @Test
        @DisplayName("Separate rounding differs from combined 15%: alcoholic 35 -> 41")
        void separateVsCombinedSmall() {
            // Separate: GST 1.75 -> 2, PST 3.5 -> 4 => 35 + 6 = 41
            // Combined 15% = 5.25 -> 5 would wrongly give 40
            assertEquals(41, calc.totalCents(35, true));
        }

        @Test
        @DisplayName("Separate rounding differs from combined 15%: alcoholic 875")
        void separateVsCombinedSpec() {
            // Combined 15% = 131.25 -> 131 would wrongly give 1006
            assertEquals(1007, calc.totalCents(875, true));
        }

        @Test
        @DisplayName("Rounds to nearest, not up (no ceiling): alcoholic 11 -> 13")
        void notCeiling() {
            // GST 0.55 -> 1, PST 1.1 -> 1 => 13 (ceiling would give 14)
            assertEquals(13, calc.totalCents(11, true));
        }

        @Test
        @DisplayName("Below half rounds down: non-alcoholic 8 -> 8")
        void belowHalfRoundsDown() {
            // GST 0.4 -> 0
            assertEquals(8, calc.totalCents(8, false));
        }

        @Test
        @DisplayName("Just above half rounds up: non-alcoholic 11 -> 12")
        void justAboveHalf() {
            // GST 0.55 -> 1
            assertEquals(12, calc.totalCents(11, false));
        }
    }

    // ---------------------------------------------------------------
    // R4 - total and zero
    // ---------------------------------------------------------------
    @Nested
    @DisplayName("R4: total and zero subtotal")
    class TotalAndZero {

        @ParameterizedTest(name = "zero subtotal, alcoholic={0}")
        @ValueSource(booleans = {true, false})
        void zeroReturnsZero(boolean alcoholic) {
            assertEquals(0, calc.totalCents(0, alcoholic));
        }

        @Test
        void totalNeverLessThanSubtotal() {
            for (int s = 0; s <= 2000; s++) {
                assertTrue(calc.totalCents(s, false) >= s, "non-alcoholic " + s);
                assertTrue(calc.totalCents(s, true) >= calc.totalCents(s, false), "alcoholic " + s);
            }
        }

        @Test
        void matchesReferenceForRange() {
            for (int s = 0; s <= 5000; s++) {
                int gst = (s * 5 + 50) / 100;   // half-up for non-negative
                int pst = (s * 10 + 50) / 100;
                assertEquals(s + gst, calc.totalCents(s, false), "non-alcoholic " + s);
                assertEquals(s + gst + pst, calc.totalCents(s, true), "alcoholic " + s);
            }
        }

        @Test
        void repeatableCalls() {
            assertEquals(calc.totalCents(875, true), calc.totalCents(875, true));
            assertEquals(1007, calc.totalCents(875, true));
            assertEquals(919, calc.totalCents(875, false));
            assertEquals(1007, calc.totalCents(875, true));
        }
    }

    // ---------------------------------------------------------------
    // R5 - negative subtotal
    // ---------------------------------------------------------------
    @Nested
    @DisplayName("R5: negative subtotal")
    class Negative {

        @ParameterizedTest(name = "negative {0}, alcoholic")
        @ValueSource(ints = {-1, -100, -875, Integer.MIN_VALUE})
        void negativeAlcoholicThrows(int subtotal) {
            assertThrows(IllegalArgumentException.class, () -> calc.totalCents(subtotal, true));
        }

        @ParameterizedTest(name = "negative {0}, non-alcoholic")
        @ValueSource(ints = {-1, -100, -875, Integer.MIN_VALUE})
        void negativeNonAlcoholicThrows(int subtotal) {
            assertThrows(IllegalArgumentException.class, () -> calc.totalCents(subtotal, false));
        }
    }
}
```

Notes:
- `matchesReferenceForRange` checks subtotals 0–5000 against an exact integer half-up formula. That catches floating-point errors such as `0.05 * s` landing at `x.4999...`.
- Overflow at very large subtotals is not tested, because the spec doesn't define it. The largest value tested is 10,000,000 cents.
