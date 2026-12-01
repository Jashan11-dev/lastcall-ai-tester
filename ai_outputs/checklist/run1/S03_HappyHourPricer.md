Below is a JUnit 5 test class for `HappyHourPricerImpl`. I worked out every expected value by hand from the specification.

**Checklist coverage**

1. **Requirements:** every test method name starts with its requirement ID (R1 to R5).
2. **Examples:** 999 at happy hour gives 750 (discount 249). The four times named in R1 (15:00, 17:59, 14:59 and 18:00) are each asserted.
3. **Boundaries:**
   - Start of happy hour: 14:58, 14:59, 15:00 and 15:01.
   - End of happy hour: 17:58, 17:59, 18:00 and 18:01.
   - Hour range: -1, 0, 23 and 24.
   - Minute range: -1, 0, 59 and 60.
   - `regularCents` around zero: -1, 0 and 1.
4. **Invalid input:** `assertThrows(IllegalArgumentException.class, ...)` is used for a bad hour, a bad minute and a negative `regularCents`, both inside and outside happy hour.
5. **Special values:** 0 cents is tested inside and outside happy hour, plus 1 cent, `Integer.MIN_VALUE` cents and a large (non-overflowing) price. The extreme hour and minute values are also covered.
6. **Rounding:** the inputs are chosen so that integer division (rounding down) gives a different answer than rounding to nearest or rounding up. Examples: 2 → 2 (0.5 discount dropped), 3 → 3 (0.75 dropped), 6 → 5 (1.5 → 1), 7 → 6 (1.75 → 1) and 999 → 750 (249.75 → 249).
7. **State:** the class has no state in the spec. One test checks that repeated and interleaved calls give the same results, including after a rejected call.
8. **Spec only:** I did not test `regularCents` values where `regularCents * 25` overflows an `int`, because the spec does not say what should happen there.

```java
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;
import org.junit.jupiter.params.provider.ValueSource;

class HappyHourPricerTest {

    private HappyHourPricer pricer;

    @BeforeEach
    void setUp() {
        pricer = new HappyHourPricerImpl();
    }

    // ------------------------------------------------------------------
    // R1 - happy hour window [15:00, 18:00)
    // (1000 cents: happy hour price = 1000 - 250 = 750, otherwise 1000)
    // ------------------------------------------------------------------

    @Test
    @DisplayName("R1: 15:00 is happy hour (start inclusive)")
    void r1_startExactly1500_isHappyHour() {
        assertEquals(750, pricer.priceCents(1000, 15, 0));
    }

    @Test
    @DisplayName("R1: 15:01 is happy hour (one minute inside start)")
    void r1_oneMinuteAfterStart_isHappyHour() {
        assertEquals(750, pricer.priceCents(1000, 15, 1));
    }

    @Test
    @DisplayName("R1: 14:59 is not happy hour (one minute before start)")
    void r1_oneMinuteBeforeStart_isNotHappyHour() {
        assertEquals(1000, pricer.priceCents(1000, 14, 59));
    }

    @Test
    @DisplayName("R1: 14:58 is not happy hour")
    void r1_twoMinutesBeforeStart_isNotHappyHour() {
        assertEquals(1000, pricer.priceCents(1000, 14, 58));
    }

    @Test
    @DisplayName("R1: 14:00 is not happy hour (hour before, minute 0)")
    void r1_hour14Minute0_isNotHappyHour() {
        assertEquals(1000, pricer.priceCents(1000, 14, 0));
    }

    @Test
    @DisplayName("R1: 17:59 is happy hour (last minute)")
    void r1_lastMinute1759_isHappyHour() {
        assertEquals(750, pricer.priceCents(1000, 17, 59));
    }

    @Test
    @DisplayName("R1: 17:58 is happy hour")
    void r1_1758_isHappyHour() {
        assertEquals(750, pricer.priceCents(1000, 17, 58));
    }

    @Test
    @DisplayName("R1: 17:00 is happy hour")
    void r1_1700_isHappyHour() {
        assertEquals(750, pricer.priceCents(1000, 17, 0));
    }

    @Test
    @DisplayName("R1: 16:30 is happy hour (middle of window)")
    void r1_middleOfWindow_isHappyHour() {
        assertEquals(750, pricer.priceCents(1000, 16, 30));
    }

    @Test
    @DisplayName("R1: 18:00 is not happy hour (end exclusive)")
    void r1_endExactly1800_isNotHappyHour() {
        assertEquals(1000, pricer.priceCents(1000, 18, 0));
    }

    @Test
    @DisplayName("R1: 18:01 is not happy hour")
    void r1_oneMinuteAfterEnd_isNotHappyHour() {
        assertEquals(1000, pricer.priceCents(1000, 18, 1));
    }

    @Test
    @DisplayName("R1: 18:59 is not happy hour")
    void r1_1859_isNotHappyHour() {
        assertEquals(1000, pricer.priceCents(1000, 18, 59));
    }

    @ParameterizedTest(name = "R1: {0}:{1} is happy hour")
    @CsvSource({ "15,0", "15,30", "15,59", "16,0", "16,59", "17,0", "17,59" })
    void r1_allHappyHoursDiscounted(int hour, int minute) {
        assertEquals(750, pricer.priceCents(1000, hour, minute));
    }

    @ParameterizedTest(name = "R1: {0}:{1} is not happy hour")
    @CsvSource({ "0,0", "0,59", "12,0", "14,59", "18,0", "20,30", "23,0", "23,59" })
    void r1_nonHappyHoursNotDiscounted(int hour, int minute) {
        assertEquals(1000, pricer.priceCents(1000, hour, minute));
    }

    // ------------------------------------------------------------------
    // R2 - 25% off, discount = regularCents * 25 / 100 (rounded down)
    // ------------------------------------------------------------------

    @Test
    @DisplayName("R2: spec example 999 -> discount 249 -> 750")
    void r2_specExample999_gives750() {
        assertEquals(750, pricer.priceCents(999, 16, 0));
    }

    @Test
    @DisplayName("R2: 1000 -> discount 250 -> 750 (exact quarter)")
    void r2_exactQuarter1000_gives750() {
        assertEquals(750, pricer.priceCents(1000, 16, 0));
    }

    @Test
    @DisplayName("R2: 100 -> discount 25 -> 75")
    void r2_100_gives75() {
        assertEquals(75, pricer.priceCents(100, 16, 0));
    }

    @Test
    @DisplayName("R2: 1 -> discount 0 (0.25 rounded down) -> 1")
    void r2_oneCent_noDiscount() {
        assertEquals(1, pricer.priceCents(1, 16, 0));
    }

    @Test
    @DisplayName("R2: 2 -> discount 0 (exact half 0.5 rounded down) -> 2")
    void r2_twoCents_exactHalfDiscountRoundedDown() {
        assertEquals(2, pricer.priceCents(2, 16, 0));
    }

    @Test
    @DisplayName("R2: 3 -> discount 0 (0.75 rounded down, not up) -> 3")
    void r2_threeCents_discountAboveHalfStillRoundedDown() {
        assertEquals(3, pricer.priceCents(3, 16, 0));
    }

    @Test
    @DisplayName("R2: 4 -> discount 1 (smallest price with a nonzero discount) -> 3")
    void r2_fourCents_firstNonZeroDiscount() {
        assertEquals(3, pricer.priceCents(4, 16, 0));
    }

    @Test
    @DisplayName("R2: 5 -> discount 1 (1.25 rounded down) -> 4")
    void r2_fiveCents_discountJustBelowHalfRoundedDown() {
        assertEquals(4, pricer.priceCents(5, 16, 0));
    }

    @Test
    @DisplayName("R2: 6 -> discount 1 (exact half 1.5 rounded down) -> 5")
    void r2_sixCents_exactHalfRoundedDown() {
        assertEquals(5, pricer.priceCents(6, 16, 0));
    }

    @Test
    @DisplayName("R2: 7 -> discount 1 (1.75 rounded down) -> 6")
    void r2_sevenCents_discountAboveHalfRoundedDown() {
        assertEquals(6, pricer.priceCents(7, 16, 0));
    }

    @Test
    @DisplayName("R2: 8 -> discount 2 -> 6")
    void r2_eightCents_exactDiscount() {
        assertEquals(6, pricer.priceCents(8, 16, 0));
    }

    @Test
    @DisplayName("R2: 1002 -> discount 250 (250.5 rounded down) -> 752")
    void r2_1002_exactHalfRoundedDown() {
        assertEquals(752, pricer.priceCents(1002, 16, 0));
    }

    @Test
    @DisplayName("R2: 1003 -> discount 250 (250.75 rounded down) -> 753")
    void r2_1003_aboveHalfRoundedDown() {
        assertEquals(753, pricer.priceCents(1003, 16, 0));
    }

    @Test
    @DisplayName("R2: 1001 -> discount 250 (250.25 rounded down) -> 751")
    void r2_1001_belowHalfRoundedDown() {
        assertEquals(751, pricer.priceCents(1001, 16, 0));
    }

    @Test
    @DisplayName("R2: 0 cents during happy hour -> 0")
    void r2_zeroCentsDuringHappyHour_isZero() {
        assertEquals(0, pricer.priceCents(0, 15, 0));
    }

    @Test
    @DisplayName("R2: large price 80,000,000 -> discount 20,000,000 -> 60,000,000")
    void r2_largePrice_noOverflow() {
        assertEquals(60_000_000, pricer.priceCents(80_000_000, 17, 59));
    }

    @Test
    @DisplayName("R2: 85,899,345 (largest value whose *25 fits in int) -> discount 21,474,836 -> 64,424,509")
    void r2_largestNonOverflowingPrice() {
        // 85,899,345 * 25 = 2,147,483,625 <= Integer.MAX_VALUE
        // discount = 2,147,483,625 / 100 = 21,474,836
        assertEquals(64_424_509, pricer.priceCents(85_899_345, 15, 0));
    }

    @ParameterizedTest(name = "R2: {0} cents at happy hour -> {1}")
    @CsvSource({
            "0,0", "1,1", "2,2", "3,3", "4,3", "5,4", "6,5", "7,6", "8,6",
            "99,75", "100,75", "250,188", "399,300", "999,750", "1000,750", "1234,926"
    })
    void r2_discountTable(int regular, int expected) {
        // 99:  99*25=2475/100=24  -> 75
        // 250: 6250/100=62        -> 188
        // 399: 9975/100=99        -> 300
        // 1234: 30850/100=308     -> 926
        assertEquals(expected, pricer.priceCents(regular, 16, 15));
    }

    // ------------------------------------------------------------------
    // R3 - outside happy hour price unchanged
    // ------------------------------------------------------------------

    @Test
    @DisplayName("R3: 999 outside happy hour is unchanged")
    void r3_999OutsideHappyHour_unchanged() {
        assertEquals(999, pricer.priceCents(999, 12, 0));
    }

    @Test
    @DisplayName("R3: 0 outside happy hour stays 0")
    void r3_zeroOutsideHappyHour_unchanged() {
        assertEquals(0, pricer.priceCents(0, 10, 0));
    }

    @Test
    @DisplayName("R3: 1 cent at 18:00 stays 1")
    void r3_oneCentAtEnd_unchanged() {
        assertEquals(1, pricer.priceCents(1, 18, 0));
    }

    @Test
    @DisplayName("R3: large price at midnight unchanged")
    void r3_largePriceAtMidnight_unchanged() {
        assertEquals(80_000_000, pricer.priceCents(80_000_000, 0, 0));
    }

    @Test
    @DisplayName("R3: Integer.MAX_VALUE outside happy hour unchanged")
    void r3_maxIntOutsideHappyHour_unchanged() {
        assertEquals(Integer.MAX_VALUE, pricer.priceCents(Integer.MAX_VALUE, 23, 59));
    }

    @Test
    @DisplayName("R3: 7 cents at 14:59 unchanged (would be 6 during happy hour)")
    void r3_sevenCentsJustBeforeHappyHour_unchanged() {
        assertEquals(7, pricer.priceCents(7, 14, 59));
    }

    // ------------------------------------------------------------------
    // R4 - hour 0..23, minute 0..59
    // ------------------------------------------------------------------

    @Test
    @DisplayName("R4: hour 0 is valid")
    void r4_hourZero_valid() {
        assertEquals(500, pricer.priceCents(500, 0, 30));
    }

    @Test
    @DisplayName("R4: hour 23 is valid")
    void r4_hour23_valid() {
        assertEquals(500, pricer.priceCents(500, 23, 30));
    }

    @Test
    @DisplayName("R4: hour -1 throws")
    void r4_hourMinusOne_throws() {
        assertThrows(IllegalArgumentException.class, () -> pricer.priceCents(500, -1, 0));
    }

    @Test
    @DisplayName("R4: hour 24 throws")
    void r4_hour24_throws() {
        assertThrows(IllegalArgumentException.class, () -> pricer.priceCents(500, 24, 0));
    }

    @Test
    @DisplayName("R4: hour 24 minute 0 throws (not treated as midnight)")
    void r4_hour24Minute0_throws() {
        assertThrows(IllegalArgumentException.class, () -> pricer.priceCents(0, 24, 0));
    }

    @Test
    @DisplayName("R4: hour Integer.MIN_VALUE throws")
    void r4_hourMinInt_throws() {
        assertThrows(IllegalArgumentException.class, () -> pricer.priceCents(500, Integer.MIN_VALUE, 0));
    }

    @Test
    @DisplayName("R4: hour Integer.MAX_VALUE throws")
    void r4_hourMaxInt_throws() {
        assertThrows(IllegalArgumentException.class, () -> pricer.priceCents(500, Integer.MAX_VALUE, 0));
    }

    @Test
    @DisplayName("R4: hour 39 throws (15 + 24, must not wrap into happy hour)")
    void r4_hourWrappingIntoHappyHour_throws() {
        assertThrows(IllegalArgumentException.class, () -> pricer.priceCents(1000, 39, 0));
    }

    @Test
    @DisplayName("R4: minute 0 is valid")
    void r4_minuteZero_valid() {
        assertEquals(500, pricer.priceCents(500, 10, 0));
    }

    @Test
    @DisplayName("R4: minute 59 is valid")
    void r4_minute59_valid() {
        assertEquals(500, pricer.priceCents(500, 10, 59));
    }

    @Test
    @DisplayName("R4: minute -1 throws")
    void r4_minuteMinusOne_throws() {
        assertThrows(IllegalArgumentException.class, () -> pricer.priceCents(500, 10, -1));
    }

    @Test
    @DisplayName("R4: minute 60 throws")
    void r4_minute60_throws() {
        assertThrows(IllegalArgumentException.class, () -> pricer.priceCents(500, 10, 60));
    }

    @Test
    @DisplayName("R4: minute 60 at 14:xx throws (must not roll over into 15:00)")
    void r4_minute60BeforeHappyHour_throws() {
        assertThrows(IllegalArgumentException.class, () -> pricer.priceCents(1000, 14, 60));
    }

    @Test
    @DisplayName("R4: minute -1 at 18:xx throws (must not roll back into 17:59)")
    void r4_minuteMinusOneAtEnd_throws() {
        assertThrows(IllegalArgumentException.class, () -> pricer.priceCents(1000, 18, -1));
    }

    @Test
    @DisplayName("R4: invalid minute during happy hour still throws")
    void r4_invalidMinuteDuringHappyHour_throws() {
        assertThrows(IllegalArgumentException.class, () -> pricer.priceCents(1000, 16, 60));
    }

    @Test
    @DisplayName("R4: minute Integer.MAX_VALUE throws")
    void r4_minuteMaxInt_throws() {
        assertThrows(IllegalArgumentException.class, () -> pricer.priceCents(500, 10, Integer.MAX_VALUE));
    }

    @Test
    @DisplayName("R4: minute Integer.MIN_VALUE throws")
    void r4_minuteMinInt_throws() {
        assertThrows(IllegalArgumentException.class, () -> pricer.priceCents(500, 10, Integer.MIN_VALUE));
    }

    @Test
    @DisplayName("R4: both hour and minute invalid throws")
    void r4_bothInvalid_throws() {
        assertThrows(IllegalArgumentException.class, () -> pricer.priceCents(500, 24, 60));
    }

    @Test
    @DisplayName("R4: invalid hour with 0 cents still throws")
    void r4_invalidHourWithZeroCents_throws() {
        assertThrows(IllegalArgumentException.class, () -> pricer.priceCents(0, -1, 0));
    }

    @ParameterizedTest(name = "R4: hour {0} throws")
    @ValueSource(ints = { -100, -2, -1, 24, 25, 100 })
    void r4_invalidHours_throw(int hour) {
        assertThrows(IllegalArgumentException.class, () -> pricer.priceCents(500, hour, 0));
    }

    @ParameterizedTest(name = "R4: minute {0} throws")
    @ValueSource(ints = { -100, -2, -1, 60, 61, 100 })
    void r4_invalidMinutes_throw(int minute) {
        assertThrows(IllegalArgumentException.class, () -> pricer.priceCents(500, 16, minute));
    }

    // ------------------------------------------------------------------
    // R5 - regularCents must be >= 0
    // ------------------------------------------------------------------

    @Test
    @DisplayName("R5: -1 cents outside happy hour throws")
    void r5_minusOneOutsideHappyHour_throws() {
        assertThrows(IllegalArgumentException.class, () -> pricer.priceCents(-1, 12, 0));
    }

    @Test
    @DisplayName("R5: -1 cents during happy hour throws")
    void r5_minusOneDuringHappyHour_throws() {
        assertThrows(IllegalArgumentException.class, () -> pricer.priceCents(-1, 16, 0));
    }

    @Test
    @DisplayName("R5: -100 cents throws")
    void r5_minus100_throws() {
        assertThrows(IllegalArgumentException.class, () -> pricer.priceCents(-100, 15, 0));
    }

    @Test
    @DisplayName("R5: Integer.MIN_VALUE cents throws")
    void r5_minIntCents_throws() {
        assertThrows(IllegalArgumentException.class, () -> pricer.priceCents(Integer.MIN_VALUE, 10, 0));
    }

    @Test
    @DisplayName("R5: 0 cents is allowed (outside happy hour)")
    void r5_zeroAllowedOutsideHappyHour() {
        assertEquals(0, pricer.priceCents(0, 9, 0));
    }

    @Test
    @DisplayName("R5: 0 cents is allowed (during happy hour)")
    void r5_zeroAllowedDuringHappyHour() {
        assertEquals(0, pricer.priceCents(0, 17, 59));
    }

    @Test
    @DisplayName("R5: 1 cent is allowed")
    void r5_oneCentAllowed() {
        assertEquals(1, pricer.priceCents(1, 9, 0));
    }

    @Test
    @DisplayName("R5: negative cents with invalid time throws IllegalArgumentException")
    void r5_negativeCentsAndInvalidTime_throws() {
        assertThrows(IllegalArgumentException.class, () -> pricer.priceCents(-1, 24, 60));
    }

    // ------------------------------------------------------------------
    // Sequences - the pricer has no observable state; results must not
    // depend on earlier calls, including rejected ones.
    // ------------------------------------------------------------------

    @Test
    @DisplayName("R1-R5: repeated and interleaved calls give consistent results, also after a rejected call")
    void sequence_callsAreIndependent() {
        assertEquals(750, pricer.priceCents(999, 15, 0));
        assertEquals(999, pricer.priceCents(999, 18, 0));
        assertThrows(IllegalArgumentException.class, () -> pricer.priceCents(-1, 15, 0));
        assertEquals(750, pricer.priceCents(999, 15, 0));
        assertThrows(IllegalArgumentException.class, () -> pricer.priceCents(999, 24, 0));
        assertEquals(999, pricer.priceCents(999, 14, 59));
        assertEquals(750, pricer.priceCents(999, 17, 59));
    }

    @Test
    @DisplayName("Separate instances behave identically")
    void sequence_separateInstancesBehaveTheSame() {
        HappyHourPricer other = new HappyHourPricerImpl();
        assertEquals(pricer.priceCents(999, 16, 0), other.priceCents(999, 16, 0));
        assertEquals(750, other.priceCents(999, 16, 0));
    }
}
```
