Here is a JUnit 5 test class for `HappyHourPricerImpl`. I worked every expected value out by hand from the specification. These are the main values:

- R2 formula `discount = regularCents * 25 / 100` (integer division), `price = regularCents - discount`:
  - 999 -> 249 -> 750 (the specification example)
  - 1000 -> 250 -> 750; 1001 -> 250 -> 751; 1003 -> 250 -> 753; 1004 -> 251 -> 753
  - 100 -> 25 -> 75; 1 -> 0 -> 1; 2 -> 0 (exact half 0.5 rounds down) -> 2; 3 -> 0 -> 3; 4 -> 1 -> 3
  - 6 -> 1 (exact half 1.5 rounds down) -> 5; 7 -> 1 (1.75 rounds down) -> 6; 10 -> 2 (2.5 rounds down) -> 8
  - 0 -> 0
- Time boundaries: 14:59 (no), 15:00 (yes), 15:01 (yes), 17:58 and 17:59 (yes), 18:00 (no), 18:01 (no).
- Invalid input: hour -1 and 24, minute -1 and 60, and negative `regularCents`. The edges 0/23 and 0/59 are valid.

The specification doesn't say what happens when `regularCents * 25` overflows during happy hour. So the "maximum" case uses `Integer.MAX_VALUE` only outside happy hour, where R3 clearly says the price comes back unchanged.

```java
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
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
    // R1: happy hour window [15:00, 18:00)
    // ---------------------------------------------------------------

    @Test
    @DisplayName("R1: 15:00 is the inclusive start of happy hour")
    void r1_startBoundary_1500_isHappyHour() {
        assertEquals(75, pricer.priceCents(100, 15, 0));
    }

    @Test
    @DisplayName("R1: 15:01 (one minute inside start) is happy hour")
    void r1_oneMinuteAfterStart_1501_isHappyHour() {
        assertEquals(75, pricer.priceCents(100, 15, 1));
    }

    @Test
    @DisplayName("R1: 14:59 (one minute before start) is not happy hour")
    void r1_oneMinuteBeforeStart_1459_isNotHappyHour() {
        assertEquals(100, pricer.priceCents(100, 14, 59));
    }

    @Test
    @DisplayName("R1: 14:00 is not happy hour")
    void r1_hour14_onTheHour_isNotHappyHour() {
        assertEquals(100, pricer.priceCents(100, 14, 0));
    }

    @Test
    @DisplayName("R1: 17:59 is the last happy-hour minute")
    void r1_lastMinute_1759_isHappyHour() {
        assertEquals(75, pricer.priceCents(100, 17, 59));
    }

    @Test
    @DisplayName("R1: 17:58 is happy hour")
    void r1_1758_isHappyHour() {
        assertEquals(75, pricer.priceCents(100, 17, 58));
    }

    @Test
    @DisplayName("R1: 18:00 is the exclusive end, not happy hour")
    void r1_endBoundary_1800_isNotHappyHour() {
        assertEquals(100, pricer.priceCents(100, 18, 0));
    }

    @Test
    @DisplayName("R1: 18:01 (one minute after end) is not happy hour")
    void r1_oneMinuteAfterEnd_1801_isNotHappyHour() {
        assertEquals(100, pricer.priceCents(100, 18, 1));
    }

    @Test
    @DisplayName("R1: 16:30 (middle of the window) is happy hour")
    void r1_middleOfWindow_1630_isHappyHour() {
        assertEquals(75, pricer.priceCents(100, 16, 30));
    }

    @ParameterizedTest(name = "R1: {0}:{1} is happy hour")
    @CsvSource({
            "15, 0",
            "15, 59",
            "16, 0",
            "16, 59",
            "17, 0",
            "17, 59"
    })
    void r1_allHappyHoursAreDiscounted(int hour, int minute) {
        assertEquals(750, pricer.priceCents(1000, hour, minute));
    }

    @ParameterizedTest(name = "R1/R3: {0}:{1} is not happy hour")
    @CsvSource({
            "0, 0",
            "0, 59",
            "12, 0",
            "14, 0",
            "14, 59",
            "18, 0",
            "18, 59",
            "23, 0",
            "23, 59"
    })
    void r1_hoursOutsideWindowAreNotDiscounted(int hour, int minute) {
        assertEquals(1000, pricer.priceCents(1000, hour, minute));
    }

    // ---------------------------------------------------------------
    // R2: 25% off, discount rounded down
    // ---------------------------------------------------------------

    @Test
    @DisplayName("R2: spec example 999 -> discount 249 -> price 750")
    void r2_specExample_999_gives750() {
        assertEquals(750, pricer.priceCents(999, 16, 0));
    }

    @Test
    @DisplayName("R2: 1000 -> discount 250 -> price 750")
    void r2_exactQuarter_1000_gives750() {
        assertEquals(750, pricer.priceCents(1000, 16, 0));
    }

    @Test
    @DisplayName("R2: 100 -> discount 25 -> price 75")
    void r2_100_gives75() {
        assertEquals(75, pricer.priceCents(100, 15, 0));
    }

    @Test
    @DisplayName("R2: 1001 -> discount 250 (250.25 rounded down) -> price 751")
    void r2_1001_discountRoundsDown_gives751() {
        assertEquals(751, pricer.priceCents(1001, 16, 0));
    }

    @Test
    @DisplayName("R2: 1003 -> discount 250 (250.75 rounded down) -> price 753")
    void r2_1003_discountAboveHalfStillRoundsDown_gives753() {
        assertEquals(753, pricer.priceCents(1003, 16, 0));
    }

    @Test
    @DisplayName("R2: 1004 -> discount 251 -> price 753")
    void r2_1004_gives753() {
        assertEquals(753, pricer.priceCents(1004, 16, 0));
    }

    @Test
    @DisplayName("R2: exact half 2 -> discount 0 (0.5 rounded down) -> price 2")
    void r2_exactHalf_2_discountRoundsDownToZero() {
        assertEquals(2, pricer.priceCents(2, 16, 0));
    }

    @Test
    @DisplayName("R2: exact half 6 -> discount 1 (1.5 rounded down) -> price 5")
    void r2_exactHalf_6_discountRoundsDownToOne() {
        assertEquals(5, pricer.priceCents(6, 16, 0));
    }

    @Test
    @DisplayName("R2: exact half 10 -> discount 2 (2.5 rounded down) -> price 8")
    void r2_exactHalf_10_discountRoundsDownToTwo() {
        assertEquals(8, pricer.priceCents(10, 16, 0));
    }

    @Test
    @DisplayName("R2: 7 -> discount 1 (1.75 rounded down) -> price 6")
    void r2_aboveHalf_7_discountRoundsDown() {
        assertEquals(6, pricer.priceCents(7, 16, 0));
    }

    @Test
    @DisplayName("R2: 1 -> discount 0 -> price 1")
    void r2_oneCent_noDiscount() {
        assertEquals(1, pricer.priceCents(1, 16, 0));
    }

    @Test
    @DisplayName("R2: 3 -> discount 0 (0.75 rounded down) -> price 3")
    void r2_threeCents_noDiscount() {
        assertEquals(3, pricer.priceCents(3, 16, 0));
    }

    @Test
    @DisplayName("R2: 4 -> discount 1 -> price 3 (smallest amount with non-zero discount)")
    void r2_fourCents_firstNonZeroDiscount() {
        assertEquals(3, pricer.priceCents(4, 16, 0));
    }

    @ParameterizedTest(name = "R2: regular {0} during happy hour -> {1}")
    @CsvSource({
            "0, 0",
            "1, 1",
            "2, 2",
            "3, 3",
            "4, 3",
            "5, 4",
            "6, 5",
            "7, 6",
            "8, 6",
            "99, 75",
            "100, 75",
            "101, 76",
            "999, 750",
            "1000, 750",
            "1001, 751",
            "1002, 752",
            "1003, 753",
            "1004, 753"
    })
    void r2_tableOfHappyHourPrices(int regular, int expected) {
        assertEquals(expected, pricer.priceCents(regular, 17, 30));
    }

    // ---------------------------------------------------------------
    // R3: outside happy hour, price unchanged
    // ---------------------------------------------------------------

    @Test
    @DisplayName("R3: 999 at 14:59 is unchanged")
    void r3_999_outside_unchanged() {
        assertEquals(999, pricer.priceCents(999, 14, 59));
    }

    @Test
    @DisplayName("R3: 999 at 18:00 is unchanged")
    void r3_999_atEnd_unchanged() {
        assertEquals(999, pricer.priceCents(999, 18, 0));
    }

    @Test
    @DisplayName("R3: Integer.MAX_VALUE outside happy hour is unchanged")
    void r3_maxValue_outside_unchanged() {
        assertEquals(Integer.MAX_VALUE, pricer.priceCents(Integer.MAX_VALUE, 9, 0));
    }

    @Test
    @DisplayName("R3: 1 cent at midnight is unchanged")
    void r3_oneCent_midnight_unchanged() {
        assertEquals(1, pricer.priceCents(1, 0, 0));
    }

    // ---------------------------------------------------------------
    // R4: hour 0-23, minute 0-59
    // ---------------------------------------------------------------

    @Test
    @DisplayName("R4: hour -1 throws IllegalArgumentException")
    void r4_hourMinusOne_throws() {
        assertThrows(IllegalArgumentException.class, () -> pricer.priceCents(100, -1, 0));
    }

    @Test
    @DisplayName("R4: hour 24 throws IllegalArgumentException")
    void r4_hour24_throws() {
        assertThrows(IllegalArgumentException.class, () -> pricer.priceCents(100, 24, 0));
    }

    @Test
    @DisplayName("R4: minute -1 throws IllegalArgumentException")
    void r4_minuteMinusOne_throws() {
        assertThrows(IllegalArgumentException.class, () -> pricer.priceCents(100, 12, -1));
    }

    @Test
    @DisplayName("R4: minute 60 throws IllegalArgumentException")
    void r4_minute60_throws() {
        assertThrows(IllegalArgumentException.class, () -> pricer.priceCents(100, 12, 60));
    }

    @Test
    @DisplayName("R4: minute 60 during happy-hour hour throws")
    void r4_minute60_duringHappyHourHour_throws() {
        assertThrows(IllegalArgumentException.class, () -> pricer.priceCents(100, 15, 60));
    }

    @Test
    @DisplayName("R4: minute -1 during happy-hour hour throws")
    void r4_minuteMinusOne_duringHappyHourHour_throws() {
        assertThrows(IllegalArgumentException.class, () -> pricer.priceCents(100, 16, -1));
    }

    @ParameterizedTest(name = "R4: invalid hour {0} throws")
    @ValueSource(ints = {Integer.MIN_VALUE, -100, -1, 24, 25, 100, Integer.MAX_VALUE})
    void r4_invalidHours_throw(int hour) {
        assertThrows(IllegalArgumentException.class, () -> pricer.priceCents(100, hour, 0));
    }

    @ParameterizedTest(name = "R4: invalid minute {0} throws")
    @ValueSource(ints = {Integer.MIN_VALUE, -100, -1, 60, 61, 100, Integer.MAX_VALUE})
    void r4_invalidMinutes_throw(int minute) {
        assertThrows(IllegalArgumentException.class, () -> pricer.priceCents(100, 10, minute));
    }

    @Test
    @DisplayName("R4: hour 0 is valid (lower edge)")
    void r4_hour0_valid() {
        assertEquals(100, pricer.priceCents(100, 0, 30));
    }

    @Test
    @DisplayName("R4: hour 23 is valid (upper edge)")
    void r4_hour23_valid() {
        assertEquals(100, pricer.priceCents(100, 23, 30));
    }

    @Test
    @DisplayName("R4: minute 0 is valid (lower edge)")
    void r4_minute0_valid() {
        assertEquals(100, pricer.priceCents(100, 10, 0));
    }

    @Test
    @DisplayName("R4: minute 59 is valid (upper edge)")
    void r4_minute59_valid() {
        assertEquals(100, pricer.priceCents(100, 10, 59));
    }

    @Test
    @DisplayName("R4: 23:59 is valid and not happy hour")
    void r4_lastMinuteOfDay_valid() {
        assertEquals(500, pricer.priceCents(500, 23, 59));
    }

    // ---------------------------------------------------------------
    // R5: regularCents must be non-negative; 0 allowed
    // ---------------------------------------------------------------

    @Test
    @DisplayName("R5: -1 cents outside happy hour throws")
    void r5_negativeOne_outsideHappyHour_throws() {
        assertThrows(IllegalArgumentException.class, () -> pricer.priceCents(-1, 10, 0));
    }

    @Test
    @DisplayName("R5: -1 cents during happy hour throws")
    void r5_negativeOne_duringHappyHour_throws() {
        assertThrows(IllegalArgumentException.class, () -> pricer.priceCents(-1, 16, 0));
    }

    @Test
    @DisplayName("R5: Integer.MIN_VALUE cents throws")
    void r5_minValue_throws() {
        assertThrows(IllegalArgumentException.class, () -> pricer.priceCents(Integer.MIN_VALUE, 16, 0));
    }

    @Test
    @DisplayName("R5: -999 cents throws")
    void r5_negative999_throws() {
        assertThrows(IllegalArgumentException.class, () -> pricer.priceCents(-999, 12, 0));
    }

    @Test
    @DisplayName("R5: 0 cents during happy hour returns 0")
    void r5_zero_duringHappyHour_returnsZero() {
        assertEquals(0, pricer.priceCents(0, 15, 0));
    }

    @Test
    @DisplayName("R5: 0 cents outside happy hour returns 0")
    void r5_zero_outsideHappyHour_returnsZero() {
        assertEquals(0, pricer.priceCents(0, 18, 0));
    }

    // ---------------------------------------------------------------
    // Combined invalid inputs (R4 + R5): any violation throws
    // ---------------------------------------------------------------

    @Test
    @DisplayName("R4/R5: negative price and invalid hour throws")
    void r4r5_negativePriceAndInvalidHour_throws() {
        assertThrows(IllegalArgumentException.class, () -> pricer.priceCents(-1, 24, 0));
    }

    @Test
    @DisplayName("R4/R5: negative price and invalid minute throws")
    void r4r5_negativePriceAndInvalidMinute_throws() {
        assertThrows(IllegalArgumentException.class, () -> pricer.priceCents(-5, 12, 60));
    }

    // ---------------------------------------------------------------
    // Sequences: same instance, repeated calls and calls after rejection
    // ---------------------------------------------------------------

    @Test
    @DisplayName("Sequence: repeated calls on one instance give consistent results")
    void sequence_repeatedCallsAreConsistent() {
        assertEquals(750, pricer.priceCents(999, 16, 0));
        assertEquals(999, pricer.priceCents(999, 18, 0));
        assertEquals(750, pricer.priceCents(999, 16, 0));
        assertEquals(999, pricer.priceCents(999, 14, 59));
    }

    @Test
    @DisplayName("Sequence: instance still works correctly after a rejected call (R4)")
    void sequence_worksAfterRejectedTime() {
        assertEquals(75, pricer.priceCents(100, 15, 0));
        assertThrows(IllegalArgumentException.class, () -> pricer.priceCents(100, 24, 0));
        assertEquals(75, pricer.priceCents(100, 15, 0));
        assertEquals(100, pricer.priceCents(100, 18, 0));
    }

    @Test
    @DisplayName("Sequence: instance still works correctly after a rejected call (R5)")
    void sequence_worksAfterRejectedPrice() {
        assertThrows(IllegalArgumentException.class, () -> pricer.priceCents(-1, 16, 0));
        assertEquals(750, pricer.priceCents(999, 16, 0));
        assertEquals(0, pricer.priceCents(0, 16, 0));
    }

    @Test
    @DisplayName("Sequence: separate instances give identical results")
    void sequence_separateInstancesAgree() {
        HappyHourPricer other = new HappyHourPricerImpl();
        assertEquals(pricer.priceCents(1003, 17, 59), other.priceCents(1003, 17, 59));
        assertEquals(753, other.priceCents(1003, 17, 59));
    }
}
```
