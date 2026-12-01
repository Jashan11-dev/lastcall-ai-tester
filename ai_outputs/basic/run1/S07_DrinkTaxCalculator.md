Here's a JUnit 5 test suite for `DrinkTaxCalculatorImpl`. It covers every requirement (R1–R5). It puts extra weight on the rounding rules: each tax rounded separately, and exact halves rounding up. The test values are chosen so that common wrong implementations fail. Examples are truncating instead of rounding, using banker's (half-even) rounding, rounding the combined 15% tax once instead of each tax separately, and charging PST on non-alcoholic items.

Expected values were worked out by hand as `round_half_up(subtotal * 5 / 100)` for GST and `round_half_up(subtotal * 10 / 100)` for PST, each added to the subtotal.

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
    @DisplayName("Implementation is usable through the DrinkTaxCalculator interface")
    void implementsInterface() {
        Object impl = new DrinkTaxCalculatorImpl();
        assertTrue(impl instanceof DrinkTaxCalculator);
    }

    // ------------------------------------------------------------------
    // R1: GST 5% applies to every item
    // ------------------------------------------------------------------
    @Nested
    @DisplayName("R1 - GST on non-alcoholic items")
    class GstOnly {

        @Test
        @DisplayName("Exact 5% with no rounding needed: 1000 -> 1050")
        void exactGst() {
            assertEquals(1050, calc.totalCents(1000, false));
        }

        @Test
        @DisplayName("Large exact amount: 1,000,000 -> 1,050,000")
        void largeExactGst() {
            assertEquals(1_050_000, calc.totalCents(1_000_000, false));
        }

        @Test
        @DisplayName("Non-alcoholic item gets no PST: 2000 -> 2100")
        void noPstForNonAlcoholic() {
            assertEquals(2100, calc.totalCents(2000, false));
        }

        @ParameterizedTest(name = "non-alcoholic {0} -> {1}")
        @CsvSource({
                "100, 105",
                "200, 210",
                "400, 420",
                "20, 21",
                "60, 63"
        })
        void exactGstValues(int subtotal, int expected) {
            assertEquals(expected, calc.totalCents(subtotal, false));
        }
    }

    // ------------------------------------------------------------------
    // R2: PST 10% applies only to alcohol (in addition to GST)
    // ------------------------------------------------------------------
    @Nested
    @DisplayName("R2 - PST on alcoholic items")
    class GstAndPst {

        @Test
        @DisplayName("Exact taxes: 1000 alcoholic -> 1000 + 50 + 100 = 1150")
        void exactGstAndPst() {
            assertEquals(1150, calc.totalCents(1000, true));
        }

        @Test
        @DisplayName("Large exact amount: 1,000,000 alcoholic -> 1,150,000")
        void largeExact() {
            assertEquals(1_150_000, calc.totalCents(1_000_000, true));
        }

        @Test
        @DisplayName("Alcoholic total exceeds non-alcoholic total by exactly the PST")
        void alcoholicDiffersByPst() {
            int alc = calc.totalCents(2000, true);
            int nonAlc = calc.totalCents(2000, false);
            assertEquals(2300, alc);
            assertEquals(2100, nonAlc);
            assertEquals(200, alc - nonAlc);
        }

        @ParameterizedTest(name = "alcoholic {0} -> {1}")
        @CsvSource({
                "100, 115",
                "200, 230",
                "20, 23",
                "60, 69"
        })
        void exactAlcoholicValues(int subtotal, int expected) {
            assertEquals(expected, calc.totalCents(subtotal, true));
        }
    }

    // ------------------------------------------------------------------
    // R3: each tax rounded separately, half up
    // ------------------------------------------------------------------
    @Nested
    @DisplayName("R3 - Rounding")
    class Rounding {

        @Test
        @DisplayName("Spec example: alcoholic 875 -> GST 44 + PST 88 -> 1007")
        void specExample() {
            assertEquals(1007, calc.totalCents(875, true));
        }

        @Test
        @DisplayName("Non-alcoholic 875 -> GST 43.75 rounds up to 44 -> 919 (truncation would give 918)")
        void roundsUpNotTruncate() {
            assertEquals(919, calc.totalCents(875, false));
        }

        @Test
        @DisplayName("Rounds down below .5: 1234 non-alcoholic -> GST 61.7->62 -> 1296")
        void roundsUpAboveHalf() {
            assertEquals(1296, calc.totalCents(1234, false));
        }

        @Test
        @DisplayName("Rounds down below .5: 1229 alcoholic -> GST 61.45->61, PST 122.9->123 -> 1413")
        void roundsDownBelowHalf() {
            assertEquals(1413, calc.totalCents(1229, true));
        }

        @Test
        @DisplayName("PST rounds down: 1234 alcoholic -> GST 62, PST 123.4->123 -> 1419")
        void pstRoundsDown() {
            assertEquals(1419, calc.totalCents(1234, true));
        }

        @Test
        @DisplayName("Exact half rounds up (not half-even): 10 non-alcoholic -> GST 0.5->1 -> 11")
        void gstHalfRoundsUpFromZero() {
            assertEquals(11, calc.totalCents(10, false));
        }

        @Test
        @DisplayName("Exact half rounds up (not half-even): 50 non-alcoholic -> GST 2.5->3 -> 53")
        void gstHalfRoundsUpEvenNeighbour() {
            assertEquals(53, calc.totalCents(50, false));
        }

        @Test
        @DisplayName("Exact half rounds up: 30 non-alcoholic -> GST 1.5->2 -> 32")
        void gstHalfRoundsUpOddNeighbour() {
            assertEquals(32, calc.totalCents(30, false));
        }

        @Test
        @DisplayName("Exact half rounds up: 1250 non-alcoholic -> GST 62.5->63 -> 1313")
        void gstHalfRoundsUpLarger() {
            assertEquals(1313, calc.totalCents(1250, false));
        }

        @Test
        @DisplayName("PST exact half rounds up (not half-even): 25 alcoholic -> GST 1.25->1, PST 2.5->3 -> 29")
        void pstHalfRoundsUp() {
            assertEquals(29, calc.totalCents(25, true));
        }

        @Test
        @DisplayName("PST exact half rounds up: 5 alcoholic -> GST 0.25->0, PST 0.5->1 -> 6")
        void pstHalfRoundsUpSmall() {
            assertEquals(6, calc.totalCents(5, true));
        }

        @Test
        @DisplayName("Taxes rounded separately, not combined: 15 alcoholic -> GST 0.75->1, PST 1.5->2 -> 18 (combined 2.25->2 would give 17)")
        void roundedSeparatelyNotCombined() {
            assertEquals(18, calc.totalCents(15, true));
        }

        @Test
        @DisplayName("Taxes rounded separately: 10 alcoholic -> GST 0.5->1, PST 1 -> 12 (combined 1.5->2 also 12, sanity)")
        void separateRoundingSmall() {
            assertEquals(12, calc.totalCents(10, true));
        }

        @Test
        @DisplayName("Taxes rounded separately: 9 alcoholic -> GST 0.45->0, PST 0.9->1 -> 10")
        void separateRoundingNine() {
            assertEquals(10, calc.totalCents(9, true));
        }

        @Test
        @DisplayName("Tiny amount: 1 cent -> both taxes round to 0 -> 1")
        void oneCent() {
            assertEquals(1, calc.totalCents(1, true));
            assertEquals(1, calc.totalCents(1, false));
        }

        @ParameterizedTest(name = "subtotal {0}, alcoholic {1} -> {2}")
        @CsvSource({
                // subtotal, alcoholic, expected
                "1,    false, 1",
                "5,    false, 5",
                "9,    false, 9",
                "10,   false, 11",
                "15,   false, 16",
                "25,   false, 26",
                "99,   false, 104",
                "1999, false, 2099",
                "1,    true,  1",
                "5,    true,  6",
                "9,    true,  10",
                "10,   true,  12",
                "15,   true,  18",
                "25,   true,  29",
                "30,   true,  35",
                "50,   true,  58",
                "99,   true,  114",
                "1250, true,  1438",
                "1999, true,  2299"
        })
        void roundingTable(int subtotal, boolean alcoholic, int expected) {
            assertEquals(expected, calc.totalCents(subtotal, alcoholic));
        }
    }

    // ------------------------------------------------------------------
    // R4: total = subtotal + GST + PST; zero subtotal -> 0
    // ------------------------------------------------------------------
    @Nested
    @DisplayName("R4 - Total and zero")
    class TotalAndZero {

        @Test
        @DisplayName("Zero subtotal, non-alcoholic -> 0")
        void zeroNonAlcoholic() {
            assertEquals(0, calc.totalCents(0, false));
        }

        @Test
        @DisplayName("Zero subtotal, alcoholic -> 0")
        void zeroAlcoholic() {
            assertEquals(0, calc.totalCents(0, true));
        }

        @Test
        @DisplayName("Total is never less than subtotal for non-negative input")
        void totalAtLeastSubtotal() {
            int[] subtotals = {0, 1, 2, 3, 7, 13, 101, 875, 4321, 99999};
            for (int s : subtotals) {
                assertTrue(calc.totalCents(s, false) >= s, "non-alcoholic " + s);
                assertTrue(calc.totalCents(s, true) >= calc.totalCents(s, false), "alcoholic " + s);
            }
        }

        @Test
        @DisplayName("Repeated calls give the same result (no hidden state)")
        void deterministic() {
            assertEquals(1007, calc.totalCents(875, true));
            assertEquals(919, calc.totalCents(875, false));
            assertEquals(1007, calc.totalCents(875, true));
            assertEquals(0, calc.totalCents(0, true));
            assertEquals(1007, calc.totalCents(875, true));
        }
    }

    // ------------------------------------------------------------------
    // R5: negative subtotal -> IllegalArgumentException
    // ------------------------------------------------------------------
    @Nested
    @DisplayName("R5 - Negative subtotal")
    class NegativeInput {

        @ParameterizedTest(name = "negative {0}, non-alcoholic throws")
        @ValueSource(ints = {-1, -10, -875, -1000, Integer.MIN_VALUE})
        void negativeNonAlcoholicThrows(int subtotal) {
            assertThrows(IllegalArgumentException.class, () -> calc.totalCents(subtotal, false));
        }

        @ParameterizedTest(name = "negative {0}, alcoholic throws")
        @ValueSource(ints = {-1, -10, -875, -1000, Integer.MIN_VALUE})
        void negativeAlcoholicThrows(int subtotal) {
            assertThrows(IllegalArgumentException.class, () -> calc.totalCents(subtotal, true));
        }

        @Test
        @DisplayName("Calculator still works after rejecting a negative input")
        void stillWorksAfterException() {
            assertThrows(IllegalArgumentException.class, () -> calc.totalCents(-5, true));
            assertEquals(1007, calc.totalCents(875, true));
        }
    }
}
```

What the suite checks:
- **R1 / R2:** GST alone on non-alcoholic items, GST plus PST on alcohol, and that the alcohol total is higher by exactly the PST.
- **R3:** the spec's 875 example; rounding up versus truncation (875 non-alcoholic gives 919, not 918); exact halves rounding up rather than to the nearest even number (10, 25, 30, 50, 1250); and separate versus combined rounding (alcoholic 15 gives 18, while rounding the combined 15% once would give 17).
- **R4:** a zero subtotal returns 0 for both flags; results stay the same across repeated calls.
- **R5:** negative subtotals, including `Integer.MIN_VALUE`, throw `IllegalArgumentException` for both flags.

The tests do not check very large subtotals near `Integer.MAX_VALUE`, because the spec doesn't say what should happen on overflow.
