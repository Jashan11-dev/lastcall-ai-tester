Here is a JUnit 5 test class for `HappyHourPricerImpl`. It covers the happy-hour boundaries (R1), the integer-division discount (R2), unchanged pricing outside happy hour (R3), time validation (R4) and price validation (R5).

```java
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;
import org.junit.jupiter.params.provider.ValueSource;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

class HappyHourPricerTest {

    private HappyHourPricer pricer;

    @BeforeEach
    void setUp() {
        pricer = new HappyHourPricerImpl();
    }

    // ---------- Type / construction ----------

    @Test
    @DisplayName("Implementation implements HappyHourPricer")
    void implementsInterface() {
        assertTrue(new HappyHourPricerImpl() instanceof HappyHourPricer);
    }

    // ---------- R1: happy hour window boundaries ----------

    @Test
    @DisplayName("R1: 15:00 is happy hour (start inclusive)")
    void startOfHappyHourIsDiscounted() {
        assertEquals(750, pricer.priceCents(1000, 15, 0));
    }

    @Test
    @DisplayName("R1: 17:59 is happy hour (last minute)")
    void lastMinuteOfHappyHourIsDiscounted() {
        assertEquals(750, pricer.priceCents(1000, 17, 59));
    }

    @Test
    @DisplayName("R1: 14:59 is not happy hour")
    void minuteBeforeHappyHourIsNotDiscounted() {
        assertEquals(1000, pricer.priceCents(1000, 14, 59));
    }

    @Test
    @DisplayName("R1: 18:00 is not happy hour (end exclusive)")
    void endOfHappyHourIsNotDiscounted() {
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
            "16, 59",
            "17, 0",
            "17, 30",
            "17, 58",
            "17, 59"
    })
    @DisplayName("R1: times inside the window are discounted")
    void timesInsideWindowAreDiscounted(int hour, int minute) {
        assertEquals(750, pricer.priceCents(1000, hour, minute));
    }

    @ParameterizedTest(name = "{0}:{1} is not happy hour")
    @CsvSource({
            "0, 0",
            "0, 59",
            "1, 0",
            "9, 30",
            "12, 0",
            "14, 0",
            "14, 30",
            "14, 58",
            "14, 59",
            "18, 0",
            "18, 1",
            "18, 30",
            "19, 0",
            "20, 15",
            "23, 0",
            "23, 59"
    })
    @DisplayName("R1/R3: times outside the window are not discounted")
    void timesOutsideWindowAreNotDiscounted(int hour, int minute) {
        assertEquals(1000, pricer.priceCents(1000, hour, minute));
    }

    @Test
    @DisplayName("R1: minute 15 in a non-happy hour does not trigger happy hour")
    void minuteValueDoesNotMatterOutsideWindow() {
        // Guards against swapped hour/minute handling
        assertEquals(1000, pricer.priceCents(1000, 10, 15));
        assertEquals(1000, pricer.priceCents(1000, 10, 17));
    }

    // ---------- R2: discount calculation ----------

    @Test
    @DisplayName("R2: spec example 999 -> 750")
    void specExample999() {
        assertEquals(750, pricer.priceCents(999, 16, 0));
    }

    @ParameterizedTest(name = "regular {0} -> happy hour price {1}")
    @CsvSource({
            "0, 0",       // discount 0
            "1, 1",       // discount 1*25/100 = 0
            "2, 2",       // discount 0
            "3, 3",       // discount 0
            "4, 3",       // discount 1
            "5, 4",       // discount 1
            "7, 6",       // discount 1
            "8, 6",       // discount 2
            "99, 75",     // discount 24
            "100, 75",    // discount 25
            "101, 76",    // discount 25
            "103, 78",    // discount 25
            "104, 78",    // discount 26
            "250, 188",   // discount 62
            "333, 250",   // discount 83
            "500, 375",   // discount 125
            "999, 750",   // discount 249
            "1000, 750",  // discount 250
            "1001, 751",  // discount 250
            "1299, 975",  // discount 324
            "1550, 1163", // discount 387
            "10000, 7500",
            "123457, 92593" // discount 30864
    })
    @DisplayName("R2: discount is regular*25/100 rounded down, price is regular - discount")
    void discountUsesIntegerDivisionRoundedDown(int regular, int expected) {
        assertEquals(expected, pricer.priceCents(regular, 16, 30));
    }

    @Test
    @DisplayName("R2: rounding favours the bar (discount rounded down, not price)")
    void discountRoundedDownNotPrice() {
        // 999 * 0.75 = 749.25; rounding the price down would give 749, the spec requires 750
        assertEquals(750, pricer.priceCents(999, 15, 0));
        // 7 * 0.75 = 5.25; rounding the price down would give 5, the spec requires 6
        assertEquals(6, pricer.priceCents(7, 17, 59));
    }

    @Test
    @DisplayName("R2: discount is identical at every point of the window")
    void discountSameAcrossWindow() {
        int a = pricer.priceCents(1234, 15, 0);
        int b = pricer.priceCents(1234, 16, 0);
        int c = pricer.priceCents(1234, 17, 59);
        assertEquals(926, a);
        assertEquals(a, b);
        assertEquals(a, c);
    }

    @Test
    @DisplayName("R2: moderately large price is discounted correctly")
    void largePriceDiscount() {
        // 20_000_000 * 25 fits in an int
        assertEquals(15_000_000, pricer.priceCents(20_000_000, 16, 0));
    }

    // ---------- R3: outside happy hour unchanged ----------

    @ParameterizedTest(name = "regular {0} unchanged outside happy hour")
    @ValueSource(ints = {0, 1, 3, 4, 99, 100, 999, 1000, 1001, 123457, 20_000_000})
    @DisplayName("R3: price is returned unchanged outside happy hour")
    void priceUnchangedOutsideHappyHour(int regular) {
        assertEquals(regular, pricer.priceCents(regular, 12, 0));
        assertEquals(regular, pricer.priceCents(regular, 14, 59));
        assertEquals(regular, pricer.priceCents(regular, 18, 0));
    }

    @Test
    @DisplayName("R3: Integer.MAX_VALUE is returned unchanged outside happy hour")
    void maxValueUnchangedOutsideHappyHour() {
        assertEquals(Integer.MAX_VALUE, pricer.priceCents(Integer.MAX_VALUE, 9, 0));
    }

    @Test
    @DisplayName("R3: repeated calls are consistent (no hidden state)")
    void repeatedCallsAreConsistent() {
        assertEquals(750, pricer.priceCents(1000, 16, 0));
        assertEquals(1000, pricer.priceCents(1000, 19, 0));
        assertEquals(750, pricer.priceCents(1000, 16, 0));
        assertEquals(1000, pricer.priceCents(1000, 19, 0));
    }

    // ---------- R4: time validation ----------

    @ParameterizedTest(name = "hour {0} is rejected")
    @ValueSource(ints = {-1, 24, 25, -100, 100, Integer.MIN_VALUE, Integer.MAX_VALUE})
    @DisplayName("R4: invalid hour throws IllegalArgumentException")
    void invalidHourThrows(int hour) {
        assertThrows(IllegalArgumentException.class, () -> pricer.priceCents(1000, hour, 0));
    }

    @ParameterizedTest(name = "minute {0} is rejected")
    @ValueSource(ints = {-1, 60, 61, -100, 100, Integer.MIN_VALUE, Integer.MAX_VALUE})
    @DisplayName("R4: invalid minute throws IllegalArgumentException")
    void invalidMinuteThrows(int minute) {
        assertThrows(IllegalArgumentException.class, () -> pricer.priceCents(1000, 12, minute));
    }

    @Test
    @DisplayName("R4: invalid minute during happy hour still throws")
    void invalidMinuteDuringHappyHourThrows() {
        assertThrows(IllegalArgumentException.class, () -> pricer.priceCents(1000, 16, 60));
        assertThrows(IllegalArgumentException.class, () -> pricer.priceCents(1000, 15, -1));
        assertThrows(IllegalArgumentException.class, () -> pricer.priceCents(1000, 17, 60));
    }

    @Test
    @DisplayName("R4: both hour and minute invalid throws")
    void bothInvalidThrows() {
        assertThrows(IllegalArgumentException.class, () -> pricer.priceCents(1000, 24, 60));
        assertThrows(IllegalArgumentException.class, () -> pricer.priceCents(1000, -1, -1));
    }

    @Test
    @DisplayName("R4: hour 24 with minute 0 (midnight as 24:00) is rejected")
    void hour24Rejected() {
        assertThrows(IllegalArgumentException.class, () -> pricer.priceCents(1000, 24, 0));
    }

    @ParameterizedTest(name = "{0}:{1} is a valid time")
    @CsvSource({
            "0, 0",
            "0, 59",
            "23, 0",
            "23, 59",
            "12, 30"
    })
    @DisplayName("R4: boundary valid times do not throw")
    void boundaryValidTimesAccepted(int hour, int minute) {
        assertEquals(500, pricer.priceCents(500, hour, minute));
    }

    @Test
    @DisplayName("R4: invalid time with price 0 still throws")
    void invalidTimeWithZeroPriceThrows() {
        assertThrows(IllegalArgumentException.class, () -> pricer.priceCents(0, 24, 0));
        assertThrows(IllegalArgumentException.class, () -> pricer.priceCents(0, 10, 60));
    }

    // ---------- R5: price validation ----------

    @ParameterizedTest(name = "regular {0} is rejected")
    @ValueSource(ints = {-1, -2, -100, -999, Integer.MIN_VALUE})
    @DisplayName("R5: negative price throws outside happy hour")
    void negativePriceThrowsOutsideHappyHour(int regular) {
        assertThrows(IllegalArgumentException.class, () -> pricer.priceCents(regular, 12, 0));
    }

    @ParameterizedTest(name = "regular {0} is rejected during happy hour")
    @ValueSource(ints = {-1, -4, -100, -999, Integer.MIN_VALUE})
    @DisplayName("R5: negative price throws during happy hour")
    void negativePriceThrowsDuringHappyHour(int regular) {
        assertThrows(IllegalArgumentException.class, () -> pricer.priceCents(regular, 16, 0));
    }

    @Test
    @DisplayName("R5: zero price is allowed during and outside happy hour")
    void zeroPriceAllowed() {
        assertEquals(0, pricer.priceCents(0, 16, 0));
        assertEquals(0, pricer.priceCents(0, 15, 0));
        assertEquals(0, pricer.priceCents(0, 12, 0));
        assertEquals(0, pricer.priceCents(0, 18, 0));
    }

    @Test
    @DisplayName("R4/R5: negative price with invalid time throws IllegalArgumentException")
    void negativePriceAndInvalidTimeThrows() {
        assertThrows(IllegalArgumentException.class, () -> pricer.priceCents(-1, 24, 60));
    }
}
```

Notes:
- The happy-hour tests check both edges of the window (14:59/15:00 and 17:59/18:00), plus times in the middle of it.
- The discount cases include small prices where the 25% discount rounds down to 0 (1, 2, 3) or to 1 (4–7). These separate "round the discount down" (which the spec asks for) from "round the final price down".
- The happy-hour prices are kept small enough that `regularCents * 25` does not overflow `int`. The spec does not say what should happen on overflow, so no test depends on it. `Integer.MAX_VALUE` is only used outside happy hour, where the price is returned unchanged.
