Here is a JUnit 5 test suite for `HappyHourPricerImpl`. It covers the happy-hour boundaries (R1), the integer-division discount (R2), unchanged prices outside happy hour (R3), time validation (R4) and price validation (R5).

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

class HappyHourPricerTest {

    private HappyHourPricer pricer;

    @BeforeEach
    void setUp() {
        pricer = new HappyHourPricerImpl();
    }

    // ---------------------------------------------------------------
    // R1 - happy hour window [15:00, 18:00)
    // ---------------------------------------------------------------
    @Nested
    @DisplayName("R1: happy hour window")
    class Window {

        @Test
        @DisplayName("15:00 is happy hour (inclusive start)")
        void startIsInclusive() {
            assertEquals(750, pricer.priceCents(1000, 15, 0));
        }

        @Test
        @DisplayName("17:59 is happy hour (last minute)")
        void lastMinuteIsHappyHour() {
            assertEquals(750, pricer.priceCents(1000, 17, 59));
        }

        @Test
        @DisplayName("14:59 is not happy hour (one minute before)")
        void minuteBeforeStartIsNotHappyHour() {
            assertEquals(1000, pricer.priceCents(1000, 14, 59));
        }

        @Test
        @DisplayName("18:00 is not happy hour (exclusive end)")
        void endIsExclusive() {
            assertEquals(1000, pricer.priceCents(1000, 18, 0));
        }

        @ParameterizedTest(name = "{0}:{1} is happy hour")
        @CsvSource({
                "15, 0",
                "15, 1",
                "15, 30",
                "15, 59",
                "16, 0",
                "16, 30",
                "17, 0",
                "17, 30",
                "17, 59"
        })
        void timesInsideWindowAreDiscounted(int hour, int minute) {
            assertEquals(750, pricer.priceCents(1000, hour, minute));
        }

        @ParameterizedTest(name = "{0}:{1} is not happy hour")
        @CsvSource({
                "0, 0",
                "0, 59",
                "9, 30",
                "12, 0",
                "14, 0",
                "14, 30",
                "14, 59",
                "18, 0",
                "18, 1",
                "18, 59",
                "19, 0",
                "23, 0",
                "23, 59"
        })
        void timesOutsideWindowAreNotDiscounted(int hour, int minute) {
            assertEquals(1000, pricer.priceCents(1000, hour, minute));
        }
    }

    // ---------------------------------------------------------------
    // R2 - 25% off, discount rounded down
    // ---------------------------------------------------------------
    @Nested
    @DisplayName("R2: happy hour discount")
    class Discount {

        @Test
        @DisplayName("Spec example: 999 -> discount 249 -> price 750")
        void specExample() {
            assertEquals(750, pricer.priceCents(999, 16, 0));
        }

        @ParameterizedTest(name = "regular {0} -> happy hour price {1}")
        @CsvSource({
                "0, 0",        // discount 0
                "1, 1",        // 25/100 = 0
                "2, 2",        // 50/100 = 0
                "3, 3",        // 75/100 = 0
                "4, 3",        // 100/100 = 1
                "5, 4",        // 125/100 = 1
                "7, 6",        // 175/100 = 1
                "8, 6",        // 200/100 = 2
                "99, 75",      // 2475/100 = 24
                "100, 75",     // 2500/100 = 25
                "101, 76",     // 2525/100 = 25
                "103, 78",     // 2575/100 = 25
                "104, 78",     // 2600/100 = 26
                "500, 375",    // 125
                "999, 750",    // 249
                "1000, 750",   // 250
                "1001, 751",   // 250
                "1234, 926",   // 308
                "1999, 1500",  // 499
                "10000, 7500"  // 2500
        })
        void discountIsRoundedDown(int regular, int expected) {
            assertEquals(expected, pricer.priceCents(regular, 16, 0));
        }

        @Test
        @DisplayName("Price is rounded in the customer's disadvantage only via the discount (discount floored, not the price)")
        void discountIsFlooredNotPrice() {
            // 3 * 25 / 100 = 0 -> price stays 3 (flooring the price would give 2)
            assertEquals(3, pricer.priceCents(3, 15, 0));
            // 7 * 25 / 100 = 1 -> price 6 (flooring 7 * 0.75 = 5.25 would give 5)
            assertEquals(6, pricer.priceCents(7, 15, 0));
        }

        @Test
        @DisplayName("Same discount at start and end of window")
        void sameDiscountAcrossWindow() {
            assertEquals(pricer.priceCents(999, 15, 0), pricer.priceCents(999, 17, 59));
        }
    }

    // ---------------------------------------------------------------
    // R3 - outside happy hour the price is unchanged
    // ---------------------------------------------------------------
    @Nested
    @DisplayName("R3: regular pricing outside happy hour")
    class Regular {

        @ParameterizedTest(name = "regular {0} stays {0} at 12:00")
        @ValueSource(ints = {0, 1, 3, 4, 7, 99, 100, 999, 1000, 1234, 100000})
        void priceUnchangedAtNoon(int regular) {
            assertEquals(regular, pricer.priceCents(regular, 12, 0));
        }

        @ParameterizedTest(name = "regular {0} stays {0} at 18:00")
        @ValueSource(ints = {0, 1, 3, 999, 1000})
        void priceUnchangedAtEndOfWindow(int regular) {
            assertEquals(regular, pricer.priceCents(regular, 18, 0));
        }

        @Test
        @DisplayName("Large price is returned unchanged outside happy hour")
        void largePriceUnchanged() {
            assertEquals(Integer.MAX_VALUE, pricer.priceCents(Integer.MAX_VALUE, 10, 0));
        }
    }

    // ---------------------------------------------------------------
    // R4 - time validation
    // ---------------------------------------------------------------
    @Nested
    @DisplayName("R4: time validation")
    class TimeValidation {

        @ParameterizedTest(name = "hour {0} is rejected")
        @ValueSource(ints = {-100, -1, 24, 25, 100, Integer.MIN_VALUE, Integer.MAX_VALUE})
        void invalidHourThrows(int hour) {
            assertThrows(IllegalArgumentException.class, () -> pricer.priceCents(1000, hour, 0));
        }

        @ParameterizedTest(name = "minute {0} is rejected")
        @ValueSource(ints = {-100, -1, 60, 61, 100, Integer.MIN_VALUE, Integer.MAX_VALUE})
        void invalidMinuteThrows(int minute) {
            assertThrows(IllegalArgumentException.class, () -> pricer.priceCents(1000, 12, minute));
        }

        @Test
        @DisplayName("Invalid minute during the happy hour hour is still rejected")
        void invalidMinuteInHappyHourHourThrows() {
            assertThrows(IllegalArgumentException.class, () -> pricer.priceCents(1000, 16, 60));
            assertThrows(IllegalArgumentException.class, () -> pricer.priceCents(1000, 15, -1));
        }

        @Test
        @DisplayName("Both hour and minute invalid is rejected")
        void bothInvalidThrows() {
            assertThrows(IllegalArgumentException.class, () -> pricer.priceCents(1000, 24, 60));
            assertThrows(IllegalArgumentException.class, () -> pricer.priceCents(1000, -1, -1));
        }

        @Test
        @DisplayName("Invalid time with price 0 is still rejected")
        void invalidTimeWithZeroPriceThrows() {
            assertThrows(IllegalArgumentException.class, () -> pricer.priceCents(0, 24, 0));
            assertThrows(IllegalArgumentException.class, () -> pricer.priceCents(0, 0, 60));
        }

        @ParameterizedTest(name = "boundary time {0}:{1} is accepted")
        @CsvSource({
                "0, 0",
                "0, 59",
                "23, 0",
                "23, 59"
        })
        void boundaryTimesAreAccepted(int hour, int minute) {
            assertEquals(500, pricer.priceCents(500, hour, minute));
        }
    }

    // ---------------------------------------------------------------
    // R5 - price validation
    // ---------------------------------------------------------------
    @Nested
    @DisplayName("R5: price validation")
    class PriceValidation {

        @ParameterizedTest(name = "regular {0} is rejected outside happy hour")
        @ValueSource(ints = {-1, -2, -100, -999, Integer.MIN_VALUE})
        void negativePriceThrowsOutsideHappyHour(int regular) {
            assertThrows(IllegalArgumentException.class, () -> pricer.priceCents(regular, 12, 0));
        }

        @ParameterizedTest(name = "regular {0} is rejected during happy hour")
        @ValueSource(ints = {-1, -2, -100, -999, Integer.MIN_VALUE})
        void negativePriceThrowsDuringHappyHour(int regular) {
            assertThrows(IllegalArgumentException.class, () -> pricer.priceCents(regular, 16, 0));
        }

        @Test
        @DisplayName("Negative price combined with invalid time is rejected")
        void negativePriceAndInvalidTimeThrows() {
            assertThrows(IllegalArgumentException.class, () -> pricer.priceCents(-1, 24, 0));
        }

        @Test
        @DisplayName("Zero is allowed outside happy hour")
        void zeroAllowedOutsideHappyHour() {
            assertEquals(0, pricer.priceCents(0, 10, 0));
        }

        @Test
        @DisplayName("Zero is allowed during happy hour")
        void zeroAllowedDuringHappyHour() {
            assertEquals(0, pricer.priceCents(0, 15, 0));
        }
    }
}
```

Notes:
- All expected values come straight from the spec's formula: `discount = regularCents * 25 / 100` (integer division), `price = regularCents - discount`.
- The discount tests avoid very large `regularCents` values during happy hour. The spec does not say what should happen when `regularCents * 25` overflows `int`, so testing that would be guessing. Outside happy hour the price is returned unchanged, so `Integer.MAX_VALUE` is safe to test there.
- When several inputs are invalid at once (for example a negative price and a bad hour), the spec does not say which check runs first. Both cases throw `IllegalArgumentException`, so the tests only check that the exception is thrown, not which check caused it.
