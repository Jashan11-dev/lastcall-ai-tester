Here is a JUnit 5 test class for `TipCalculatorImpl`. It covers each requirement (R1 to R5), including rounding edges, the inclusive percent limits, invalid inputs, and large bills near the overflow limit.

```java
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Nested;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;
import org.junit.jupiter.params.provider.ValueSource;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

class TipCalculatorTest {

    private TipCalculator newCalc() {
        return new TipCalculatorImpl();
    }

    @Test
    @DisplayName("Implements the TipCalculator interface")
    void implementsInterface() {
        TipCalculator calc = new TipCalculatorImpl();
        assertEquals(150, calc.tipCents(1000, 15));
    }

    @Nested
    @DisplayName("R1: basic calculation and rounding")
    class Rounding {

        @ParameterizedTest(name = "bill={0}, percent={1} -> {2}")
        @CsvSource({
                "1000, 15, 150",
                "2000, 20, 400",
                "100, 10, 10",
                "12345, 10, 1235",   // 1234.5 -> 1235 (half up)
                "4567, 18, 822"      // 822.06 -> 822
        })
        void exactAndSimpleResults(int bill, int percent, int expected) {
            assertEquals(expected, newCalc().tipCents(bill, percent));
        }

        @Test
        @DisplayName("Spec example: 37.5 cents rounds up to 38")
        void specExampleHalfRoundsUp() {
            // 250 * 15 / 100 = 37.5
            assertEquals(38, newCalc().tipCents(250, 15));
        }

        @ParameterizedTest(name = "half case bill={0}, percent={1} -> {2}")
        @CsvSource({
                "1, 50, 1",      // 0.5  -> 1
                "3, 50, 2",      // 1.5  -> 2
                "5, 10, 1",      // 0.5  -> 1
                "150, 1, 2",     // 1.5  -> 2
                "250, 1, 3",     // 2.5  -> 3 (not banker's rounding to 2)
                "335, 10, 34",   // 33.5 -> 34
                "450, 1, 5",     // 4.5  -> 5
                "50, 25, 13"     // 12.5 -> 13
        })
        void exactHalvesRoundUp(int bill, int percent, int expected) {
            assertEquals(expected, newCalc().tipCents(bill, percent));
        }

        @ParameterizedTest(name = "below half bill={0}, percent={1} -> {2}")
        @CsvSource({
                "1, 49, 0",      // 0.49 -> 0
                "1, 1, 0",       // 0.01 -> 0
                "149, 1, 1",     // 1.49 -> 1
                "333, 10, 33",   // 33.3 -> 33
                "101, 1, 1",     // 1.01 -> 1
                "99, 1, 1"       // 0.99 -> 1 (above half)
        })
        void belowAndAboveHalf(int bill, int percent, int expected) {
            assertEquals(expected, newCalc().tipCents(bill, percent));
        }

        @ParameterizedTest(name = "above half bill={0}, percent={1} -> {2}")
        @CsvSource({
                "1, 51, 1",      // 0.51 -> 1
                "151, 1, 2",     // 1.51 -> 2
                "199, 18, 36",   // 35.82 -> 36
                "337, 10, 34"    // 33.7 -> 34
        })
        void aboveHalfRoundsUp(int bill, int percent, int expected) {
            assertEquals(expected, newCalc().tipCents(bill, percent));
        }

        @Test
        @DisplayName("Result is not simply truncated by integer division")
        void notTruncated() {
            // 199 * 15 / 100 = 29.85 -> 30 (truncation would give 29)
            assertEquals(30, newCalc().tipCents(199, 15));
        }
    }

    @Nested
    @DisplayName("R2: percent boundaries 0 and 100 are valid")
    class ValidPercentBoundaries {

        @Test
        void zeroPercentGivesZeroTip() {
            assertEquals(0, newCalc().tipCents(12345, 0));
        }

        @Test
        void hundredPercentGivesWholeBill() {
            assertEquals(12345, newCalc().tipCents(12345, 100));
        }

        @Test
        void onePercent() {
            assertEquals(100, newCalc().tipCents(10000, 1));
        }

        @Test
        void ninetyNinePercent() {
            assertEquals(9900, newCalc().tipCents(10000, 99));
        }

        @ParameterizedTest
        @ValueSource(ints = {0, 1, 15, 50, 99, 100})
        void allValidPercentsDoNotThrow(int percent) {
            assertEquals(Math.round(1000 * percent / 100.0), newCalc().tipCents(1000, percent));
        }
    }

    @Nested
    @DisplayName("R3: percent out of range throws IllegalArgumentException")
    class InvalidPercent {

        @ParameterizedTest
        @ValueSource(ints = {-1, -2, -50, -100, 101, 102, 150, 1000, Integer.MIN_VALUE, Integer.MAX_VALUE})
        void outOfRangePercentThrows(int percent) {
            TipCalculator calc = newCalc();
            assertThrows(IllegalArgumentException.class, () -> calc.tipCents(1000, percent));
        }

        @Test
        void invalidPercentThrowsEvenWithZeroBill() {
            TipCalculator calc = newCalc();
            assertThrows(IllegalArgumentException.class, () -> calc.tipCents(0, -1));
            assertThrows(IllegalArgumentException.class, () -> calc.tipCents(0, 101));
        }
    }

    @Nested
    @DisplayName("R4: zero bill allowed, negative bill throws")
    class BillValidation {

        @ParameterizedTest
        @ValueSource(ints = {0, 1, 15, 50, 100})
        void zeroBillGivesZeroTip(int percent) {
            assertEquals(0, newCalc().tipCents(0, percent));
        }

        @ParameterizedTest
        @ValueSource(ints = {-1, -2, -100, -250, -10_000_000, Integer.MIN_VALUE})
        void negativeBillThrows(int bill) {
            TipCalculator calc = newCalc();
            assertThrows(IllegalArgumentException.class, () -> calc.tipCents(bill, 15));
        }

        @Test
        void negativeBillThrowsEvenWithZeroPercent() {
            TipCalculator calc = newCalc();
            assertThrows(IllegalArgumentException.class, () -> calc.tipCents(-1, 0));
        }

        @Test
        void negativeBillThrowsWithHundredPercent() {
            TipCalculator calc = newCalc();
            assertThrows(IllegalArgumentException.class, () -> calc.tipCents(-500, 100));
        }

        @Test
        void bothInvalidThrows() {
            TipCalculator calc = newCalc();
            assertThrows(IllegalArgumentException.class, () -> calc.tipCents(-1, 101));
            assertThrows(IllegalArgumentException.class, () -> calc.tipCents(-1, -1));
        }

        @Test
        void oneCentBill() {
            assertEquals(1, newCalc().tipCents(1, 100));
        }
    }

    @Nested
    @DisplayName("R5: large bills up to 10,000,000 cents without overflow")
    class LargeBills {

        @ParameterizedTest(name = "bill={0}, percent={1} -> {2}")
        @CsvSource({
                "10000000, 100, 10000000",
                "10000000, 99, 9900000",
                "10000000, 50, 5000000",
                "10000000, 15, 1500000",
                "10000000, 1, 100000",
                "10000000, 0, 0",
                "9999999, 100, 9999999",
                "9999999, 99, 9899999",    // 9,899,999.01 -> 9,899,999
                "9999999, 50, 5000000",    // 4,999,999.5  -> 5,000,000 (half up)
                "9999999, 15, 1500000",    // 1,499,999.85 -> 1,500,000
                "9999999, 1, 100000",      // 99,999.99    -> 100,000
                "9999951, 1, 100000",      // 99,999.51    -> 100,000
                "9999949, 1, 99999",       // 99,999.49    -> 99,999
                "9999950, 1, 100000",      // 99,999.5     -> 100,000 (half up)
                "5000000, 100, 5000000"
        })
        void largeBills(int bill, int percent, int expected) {
            assertEquals(expected, newCalc().tipCents(bill, percent));
        }

        @Test
        void largeBillResultIsNeverNegative() {
            TipCalculator calc = newCalc();
            for (int percent = 0; percent <= 100; percent++) {
                int tip = calc.tipCents(10_000_000, percent);
                assertEquals(100_000L * percent, tip, "percent=" + percent);
            }
        }
    }

    @Nested
    @DisplayName("Cross-check against a reference formula")
    class ReferenceCheck {

        private long reference(long bill, long percent) {
            long product = bill * percent;
            // round half up for non-negative values
            return (product + 50) / 100;
        }

        @Test
        void matchesReferenceForRangeOfSmallBills() {
            TipCalculator calc = newCalc();
            for (int bill = 0; bill <= 500; bill++) {
                for (int percent = 0; percent <= 100; percent++) {
                    assertEquals(reference(bill, percent), calc.tipCents(bill, percent),
                            "bill=" + bill + ", percent=" + percent);
                }
            }
        }

        @Test
        void matchesReferenceForSampledLargeBills() {
            TipCalculator calc = newCalc();
            int[] bills = {1_000_000, 2_147_483, 4_999_999, 7_777_777, 9_999_950, 9_999_999, 10_000_000};
            for (int bill : bills) {
                for (int percent = 0; percent <= 100; percent++) {
                    assertEquals(reference(bill, percent), calc.tipCents(bill, percent),
                            "bill=" + bill + ", percent=" + percent);
                }
            }
        }

        @Test
        void sameInputsGiveSameResult() {
            TipCalculator calc = newCalc();
            int first = calc.tipCents(250, 15);
            int second = calc.tipCents(250, 15);
            assertEquals(first, second);
            assertEquals(38, second);
        }
    }
}
```

What the tests cover:

- **R1 (rounding):** the spec's own example (250 x 15% = 37.5, which becomes 38), several exact halves including 2.5, which must become 3 and not 2 (so banker's rounding fails), values just below and just above a half, and a check that the result isn't simply cut off by integer division.
- **R2:** 0% and 100% are both accepted and give the right results.
- **R3:** percents just outside the range (-1, 101), far outside, and `Integer.MIN_VALUE`/`MAX_VALUE` all throw `IllegalArgumentException`. A zero bill with a bad percent also throws.
- **R4:** a bill of 0 gives a tip of 0 at any valid percent. Negative bills (including `Integer.MIN_VALUE`) throw, even at 0% or 100%.
- **R5:** bills up to 10,000,000 cents at every percent from 0 to 100, with rounding edges at that size (for example 9,999,999 x 50% = 4,999,999.5, which becomes 5,000,000).
- **Cross-check:** an exhaustive comparison against a `long`-based round-half-up formula for bills 0 to 500 and a sample of large bills.
