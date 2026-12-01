Here is a JUnit 5 test suite for `TipCalculatorImpl`. It covers every requirement: the basic formula (R1), rounding down below a half and up at exact halves, both ends of the valid percent range (R2), invalid percents (R3), zero and negative bills (R4), and large bills up to 10,000,000 cents (R5).

```java
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Nested;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;
import org.junit.jupiter.params.provider.ValueSource;

import static org.junit.jupiter.api.Assertions.assertDoesNotThrow;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

class TipCalculatorTest {

    private TipCalculator calc;

    @BeforeEach
    void setUp() {
        calc = new TipCalculatorImpl();
    }

    // ---------------------------------------------------------------
    // R1 - basic formula and rounding
    // ---------------------------------------------------------------
    @Nested
    @DisplayName("R1: billCents * percent / 100, rounded half up")
    class Formula {

        @Test
        @DisplayName("Exact result with no fractional cents")
        void exactResult() {
            // 1000 * 15 / 100 = 150.0
            assertEquals(150, calc.tipCents(1000, 15));
        }

        @Test
        @DisplayName("Spec example: 37.5 cents rounds up to 38")
        void specExampleHalfRoundsUp() {
            // 750 * 5 / 100 = 37.5
            assertEquals(38, calc.tipCents(750, 5));
        }

        @Test
        @DisplayName("Fraction below one half rounds down")
        void belowHalfRoundsDown() {
            // 1234 * 15 / 100 = 185.10
            assertEquals(185, calc.tipCents(1234, 15));
        }

        @Test
        @DisplayName("Fraction above one half rounds up")
        void aboveHalfRoundsUp() {
            // 999 * 15 / 100 = 149.85
            assertEquals(150, calc.tipCents(999, 15));
        }

        @Test
        @DisplayName("Result is not simply truncated (integer division would give 157)")
        void notTruncated() {
            // 1050 * 15 / 100 = 157.5 -> 158
            assertEquals(158, calc.tipCents(1050, 15));
        }

        @ParameterizedTest(name = "tipCents({0}, {1}) = {2}")
        @CsvSource({
                // bill, percent, expected      // exact value
                "1,    49,  0",                 // 0.49
                "1,    50,  1",                 // 0.50 -> up
                "1,    51,  1",                 // 0.51
                "1,    1,   0",                 // 0.01
                "3,    17,  1",                 // 0.51
                "10,   5,   1",                 // 0.50 -> up
                "10,   4,   0",                 // 0.40
                "10,   6,   1",                 // 0.60
                "250,  15,  38",                // 37.50 -> up
                "1235, 15,  185",               // 185.25
                "1001, 10,  100",               // 100.10
                "1999, 18,  360",               // 359.82
                "4550, 20,  910",               // 910.00
                "8333, 12,  1000",              // 999.96
                "8325, 18,  1499",              // 1498.50 -> up
                "99,   50,  50",                // 49.50 -> up
                "101,  50,  51",                // 50.50 -> up
                "100,  33,  33",                // 33.00
                "12345, 25, 3086"               // 3086.25
        })
        @DisplayName("Rounding table")
        void roundingTable(int bill, int percent, int expected) {
            assertEquals(expected, calc.tipCents(bill, percent));
        }

        @Test
        @DisplayName("Matches a reference half-up implementation over a range of inputs")
        void matchesReferenceImplementation() {
            for (int bill = 0; bill <= 2000; bill += 7) {
                for (int percent = 0; percent <= 100; percent++) {
                    assertEquals(reference(bill, percent), calc.tipCents(bill, percent),
                            "bill=" + bill + ", percent=" + percent);
                }
            }
        }

        @Test
        @DisplayName("Tip never exceeds the bill and is never negative")
        void tipWithinBounds() {
            int[] bills = {0, 1, 2, 99, 100, 101, 12345, 999_999};
            for (int bill : bills) {
                for (int percent = 0; percent <= 100; percent++) {
                    int tip = calc.tipCents(bill, percent);
                    assertTrue(tip >= 0, "negative tip for bill=" + bill + ", percent=" + percent);
                    assertTrue(tip <= bill, "tip > bill for bill=" + bill + ", percent=" + percent);
                }
            }
        }
    }

    // ---------------------------------------------------------------
    // R2 - valid percent range (inclusive bounds)
    // ---------------------------------------------------------------
    @Nested
    @DisplayName("R2: percent 0..100 inclusive is valid")
    class ValidPercent {

        @Test
        @DisplayName("0 percent is valid and gives a tip of 0")
        void zeroPercent() {
            assertEquals(0, calc.tipCents(5000, 0));
        }

        @Test
        @DisplayName("100 percent is valid and gives the whole bill")
        void hundredPercent() {
            assertEquals(5000, calc.tipCents(5000, 100));
        }

        @Test
        @DisplayName("100 percent of an odd bill returns the bill exactly")
        void hundredPercentOddBill() {
            assertEquals(1237, calc.tipCents(1237, 100));
        }

        @Test
        @DisplayName("1 percent and 99 percent (just inside the bounds) are valid")
        void justInsideBounds() {
            assertEquals(10, calc.tipCents(1000, 1));
            assertEquals(990, calc.tipCents(1000, 99));
        }

        @ParameterizedTest(name = "percent = {0} is accepted")
        @ValueSource(ints = {0, 1, 10, 15, 18, 20, 25, 50, 99, 100})
        @DisplayName("Valid percents do not throw")
        void validPercentsDoNotThrow(int percent) {
            assertDoesNotThrow(() -> calc.tipCents(1000, percent));
        }
    }

    // ---------------------------------------------------------------
    // R3 - invalid percent
    // ---------------------------------------------------------------
    @Nested
    @DisplayName("R3: percent outside 0..100 throws IllegalArgumentException")
    class InvalidPercent {

        @Test
        @DisplayName("-1 percent throws")
        void minusOne() {
            assertThrows(IllegalArgumentException.class, () -> calc.tipCents(1000, -1));
        }

        @Test
        @DisplayName("101 percent throws")
        void hundredOne() {
            assertThrows(IllegalArgumentException.class, () -> calc.tipCents(1000, 101));
        }

        @ParameterizedTest(name = "percent = {0} throws")
        @ValueSource(ints = {-1, -2, -15, -100, -101, 101, 102, 150, 200, 1000,
                Integer.MIN_VALUE, Integer.MAX_VALUE})
        @DisplayName("Out-of-range percents throw")
        void outOfRangeThrows(int percent) {
            assertThrows(IllegalArgumentException.class, () -> calc.tipCents(1000, percent));
        }

        @Test
        @DisplayName("Invalid percent throws even when the bill is 0")
        void invalidPercentWithZeroBill() {
            assertThrows(IllegalArgumentException.class, () -> calc.tipCents(0, -1));
            assertThrows(IllegalArgumentException.class, () -> calc.tipCents(0, 101));
        }

        @Test
        @DisplayName("Invalid percent throws with a large bill")
        void invalidPercentWithLargeBill() {
            assertThrows(IllegalArgumentException.class, () -> calc.tipCents(10_000_000, 101));
            assertThrows(IllegalArgumentException.class, () -> calc.tipCents(10_000_000, -1));
        }
    }

    // ---------------------------------------------------------------
    // R4 - bill validation
    // ---------------------------------------------------------------
    @Nested
    @DisplayName("R4: bill of 0 allowed, negative bill throws")
    class BillValidation {

        @ParameterizedTest(name = "bill 0 at {0}% gives 0")
        @ValueSource(ints = {0, 1, 15, 50, 99, 100})
        @DisplayName("Zero bill gives zero tip for any valid percent")
        void zeroBill(int percent) {
            assertEquals(0, calc.tipCents(0, percent));
        }

        @Test
        @DisplayName("Bill of -1 throws")
        void minusOneBill() {
            assertThrows(IllegalArgumentException.class, () -> calc.tipCents(-1, 15));
        }

        @ParameterizedTest(name = "bill = {0} throws")
        @ValueSource(ints = {-1, -2, -50, -100, -1000, -10_000_000, Integer.MIN_VALUE})
        @DisplayName("Negative bills throw")
        void negativeBillsThrow(int bill) {
            assertThrows(IllegalArgumentException.class, () -> calc.tipCents(bill, 15));
        }

        @Test
        @DisplayName("Negative bill throws even at 0 percent")
        void negativeBillZeroPercent() {
            assertThrows(IllegalArgumentException.class, () -> calc.tipCents(-500, 0));
        }

        @Test
        @DisplayName("Negative bill throws even at 100 percent")
        void negativeBillHundredPercent() {
            assertThrows(IllegalArgumentException.class, () -> calc.tipCents(-500, 100));
        }

        @Test
        @DisplayName("Negative bill with a small percent still throws (not rounded to 0)")
        void negativeBillSmallPercent() {
            // -1 * 1 / 100 = -0.01, which might round to 0 if not validated
            assertThrows(IllegalArgumentException.class, () -> calc.tipCents(-1, 1));
        }

        @Test
        @DisplayName("Negative bill and invalid percent together throw")
        void bothInvalid() {
            assertThrows(IllegalArgumentException.class, () -> calc.tipCents(-1, -1));
            assertThrows(IllegalArgumentException.class, () -> calc.tipCents(-1, 101));
        }

        @Test
        @DisplayName("Bill of 1 cent is valid")
        void oneCentBill() {
            assertEquals(1, calc.tipCents(1, 100));
            assertEquals(0, calc.tipCents(1, 0));
        }
    }

    // ---------------------------------------------------------------
    // R5 - large bills, no overflow
    // ---------------------------------------------------------------
    @Nested
    @DisplayName("R5: bills up to 10,000,000 cents are handled without overflow")
    class LargeBills {

        @Test
        @DisplayName("Maximum bill at 100 percent")
        void maxBillHundredPercent() {
            assertEquals(10_000_000, calc.tipCents(10_000_000, 100));
        }

        @Test
        @DisplayName("Maximum bill at 15 percent")
        void maxBillFifteenPercent() {
            assertEquals(1_500_000, calc.tipCents(10_000_000, 15));
        }

        @Test
        @DisplayName("Maximum bill at 99 percent")
        void maxBillNinetyNinePercent() {
            assertEquals(9_900_000, calc.tipCents(10_000_000, 99));
        }

        @Test
        @DisplayName("Maximum bill at 0 percent")
        void maxBillZeroPercent() {
            assertEquals(0, calc.tipCents(10_000_000, 0));
        }

        @Test
        @DisplayName("Large bill with fraction above half rounds up")
        void largeBillRoundsUp() {
            // 9,999,999 * 15 / 100 = 1,499,999.85
            assertEquals(1_500_000, calc.tipCents(9_999_999, 15));
        }

        @Test
        @DisplayName("Large bill with exact half rounds up")
        void largeBillHalfRoundsUp() {
            // 9,999,999 * 50 / 100 = 4,999,999.5
            assertEquals(5_000_000, calc.tipCents(9_999_999, 50));
        }

        @Test
        @DisplayName("Large bill with fraction below half rounds down")
        void largeBillRoundsDown() {
            // 9,999,999 * 99 / 100 = 9,899,999.01
            assertEquals(9_899_999, calc.tipCents(9_999_999, 99));
        }

        @Test
        @DisplayName("Large bill at 100 percent returns the bill exactly")
        void largeBillHundredPercent() {
            assertEquals(9_999_999, calc.tipCents(9_999_999, 100));
        }

        @ParameterizedTest(name = "bill = {0}")
        @ValueSource(ints = {1_000_000, 2_147_483, 5_000_001, 7_654_321, 9_999_999, 10_000_000})
        @DisplayName("Large bills match the reference for every valid percent")
        void largeBillsMatchReference(int bill) {
            for (int percent = 0; percent <= 100; percent++) {
                int tip = calc.tipCents(bill, percent);
                assertEquals(reference(bill, percent), tip,
                        "bill=" + bill + ", percent=" + percent);
                assertTrue(tip >= 0, "overflow produced a negative tip");
            }
        }
    }

    // ---------------------------------------------------------------
    // Helper: reference implementation using long arithmetic.
    // Round half up for non-negative values: floor((x * 2 + 100) / 200)
    // is equivalent to (x + 50) / 100 for x >= 0.
    // ---------------------------------------------------------------
    private static int reference(int bill, int percent) {
        long product = (long) bill * percent;
        return (int) ((product + 50L) / 100L);
    }
}
```

**Notes on the test design**

- **Rounding:** The table includes values just below, exactly at, and just above a half cent (for example 0.49, 0.50 and 0.51). This catches implementations that truncate, use banker's rounding (half-even), or round half down. Cases like `10 x 5% = 0.5 -> 1` and `250 x 15% = 37.5 -> 38` would fail under half-even rounding, because the nearest even number would be 0 and 38 respectively, and the 0.5 case shows the difference.
- **Bounds:** Both inclusive edges (0 and 100) and the values just outside them (-1 and 101) are tested, as well as `Integer.MIN_VALUE` and `Integer.MAX_VALUE`.
- **Negative bills:** `tipCents(-1, 1)` checks that validation happens before rounding, because -0.01 could otherwise round silently to 0.
- **Overflow:** The large-bill tests compare against a reference that uses `long` arithmetic, and they also check that the tip is never negative.
- Behaviour for bills above 10,000,000 is not specified, so those are not tested.
