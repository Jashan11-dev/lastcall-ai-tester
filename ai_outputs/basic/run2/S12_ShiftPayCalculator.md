Here is a JUnit 5 test suite for `ShiftPayCalculatorImpl`. It covers each requirement (R1 to R5), the band boundaries (480/481, 720/721, 1440/1441), rounding once at the end with halves going up, and inputs large enough that intermediate products would overflow `int` even though the final answer fits.

How the expected values were worked out: exact pay = (2·rate·b1 + 3·rate·b2 + 4·rate·b3) / 120, where b1, b2 and b3 are the minutes in each band. That value is then rounded half-up to a whole cent.

```java
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Nested;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;
import org.junit.jupiter.params.provider.ValueSource;

class ShiftPayCalculatorTest {

    private ShiftPayCalculator newCalc() {
        return new ShiftPayCalculatorImpl();
    }

    // ---------------------------------------------------------------
    // R1 - first 480 minutes at regular rate
    // ---------------------------------------------------------------
    @Nested
    @DisplayName("R1: regular band (0-480 minutes)")
    class RegularBand {

        @Test
        void zeroMinutesPaysZero() {
            assertEquals(0, newCalc().grossPayCents(2000, 0));
        }

        @Test
        void oneFullHour() {
            assertEquals(2000, newCalc().grossPayCents(2000, 60));
        }

        @Test
        void exactlyEightHoursIsAllRegular() {
            assertEquals(16000, newCalc().grossPayCents(2000, 480));
        }

        @Test
        void justUnderEightHours() {
            // 2000 * 479 / 60 = 15966.666... -> 15967
            assertEquals(15967, newCalc().grossPayCents(2000, 479));
        }

        @Test
        void fourHoursOddRate() {
            // 1537 * 240 / 60 = 6148
            assertEquals(6148, newCalc().grossPayCents(1537, 240));
        }

        @Test
        void minimumRateOneCentForEightHours() {
            assertEquals(8, newCalc().grossPayCents(1, 480));
        }
    }

    // ---------------------------------------------------------------
    // R2 - minutes 481..720 at 1.5x
    // ---------------------------------------------------------------
    @Nested
    @DisplayName("R2: time-and-a-half band (481-720 minutes)")
    class TimeAndHalfBand {

        @Test
        void specExampleNineHours() {
            assertEquals(19000, newCalc().grossPayCents(2000, 540));
        }

        @Test
        void firstMinuteOfOvertime() {
            // 16000 + 1.5 * 2000 / 60 = 16000 + 50 = 16050
            assertEquals(16050, newCalc().grossPayCents(2000, 481));
        }

        @Test
        void exactlyTwelveHoursHasNoDoubleTime() {
            // 16000 + 1.5 * 2000 * 4 = 28000
            assertEquals(28000, newCalc().grossPayCents(2000, 720));
        }

        @Test
        void tenHours() {
            // 16000 + 1.5 * 2000 * 2 = 22000
            assertEquals(22000, newCalc().grossPayCents(2000, 600));
        }

        @Test
        void oddRateWhereOneAndHalfRateIsNotWholeCents() {
            // 1001*8 = 8008 ; 1.5 * 1001 * 1h = 1501.5 ; total 9509.5 -> 9510
            assertEquals(9510, newCalc().grossPayCents(1001, 540));
        }
    }

    // ---------------------------------------------------------------
    // R3 - minutes after 720 at 2x
    // ---------------------------------------------------------------
    @Nested
    @DisplayName("R3: double-time band (721+ minutes)")
    class DoubleTimeBand {

        @Test
        void firstMinuteOfDoubleTime() {
            // 28000 + 2 * 2000 / 60 = 28066.666... -> 28067
            assertEquals(28067, newCalc().grossPayCents(2000, 721));
        }

        @Test
        void thirteenHours() {
            // 28000 + 2 * 2000 = 32000
            assertEquals(32000, newCalc().grossPayCents(2000, 780));
        }

        @Test
        void maximumShiftOf1440Minutes() {
            // 16000 + 12000 + 2 * 2000 * 12 = 76000
            assertEquals(76000, newCalc().grossPayCents(2000, 1440));
        }

        @Test
        void maximumShiftAtOneCentRate() {
            // 8 + 6 + 24 = 38
            assertEquals(38, newCalc().grossPayCents(1, 1440));
        }

        @Test
        void fourteenHoursOddRate() {
            // 1555*8 = 12440 ; 1.5*1555*4 = 9330 ; 2*1555*2 = 6220 ; total 27990
            assertEquals(27990, newCalc().grossPayCents(1555, 840));
        }
    }

    // ---------------------------------------------------------------
    // Combined parameterised check across all bands
    // ---------------------------------------------------------------
    @ParameterizedTest(name = "rate={0}, minutes={1} -> {2}")
    @CsvSource({
            "2000, 0, 0",
            "2000, 1, 33",        // 33.333 -> 33
            "2000, 30, 1000",
            "2000, 480, 16000",
            "2000, 481, 16050",
            "2000, 540, 19000",
            "2000, 720, 28000",
            "2000, 721, 28067",
            "2000, 1440, 76000",
            "1500, 510, 13125",   // 12000 + 1.5*1500*0.5 = 12000 + 1125
            "1500, 750, 23500",   // 12000 + 9000 + 2*1500*0.5 = 23500
            "1725, 600, 18975"    // 13800 + 1.5*1725*2 = 13800 + 5175
    })
    void grossPayTable(int rate, int minutes, int expected) {
        assertEquals(expected, newCalc().grossPayCents(rate, minutes));
    }

    // ---------------------------------------------------------------
    // R4 - exact computation, single rounding at the end, half-up
    // ---------------------------------------------------------------
    @Nested
    @DisplayName("R4: rounding")
    class Rounding {

        @Test
        void exactHalfInRegularBandRoundsUp() {
            // 1 * 30 / 60 = 0.5 -> 1
            assertEquals(1, newCalc().grossPayCents(1, 30));
        }

        @Test
        void anotherExactHalfRoundsUp() {
            // 1 * 90 / 60 = 1.5 -> 2
            assertEquals(2, newCalc().grossPayCents(1, 90));
        }

        @Test
        void exactHalfWithOddRateRoundsUp() {
            // 3 * 10 / 60 = 0.5 -> 1
            assertEquals(1, newCalc().grossPayCents(3, 10));
        }

        @Test
        void belowHalfRoundsDown() {
            // 1 * 20 / 60 = 0.333 -> 0
            assertEquals(0, newCalc().grossPayCents(1, 20));
        }

        @Test
        void aboveHalfRoundsUpNotTruncated() {
            // 100 * 1 / 60 = 1.666 -> 2 (truncation would give 1)
            assertEquals(2, newCalc().grossPayCents(100, 1));
        }

        @Test
        void exactHalfInTimeAndHalfBandRoundsUp() {
            // 8 + 1.5 * 1 * 20 / 60 = 8 + 0.5 = 8.5 -> 9
            assertEquals(9, newCalc().grossPayCents(1, 500));
        }

        @Test
        void exactHalfInDoubleTimeBandRoundsUp() {
            // 8 + 6 + 2 * 1 * 15 / 60 = 14.5 -> 15
            assertEquals(15, newCalc().grossPayCents(1, 735));
        }

        @Test
        void doesNotRoundPerMinute() {
            // 1 * 7 / 60 = 0.1166 -> 0 (per-minute rounding up would give 7)
            assertEquals(0, newCalc().grossPayCents(1, 7));
        }

        @Test
        void doesNotTruncatePerMinuteRate() {
            // 59 * 60 / 60 = 59 exactly (59/60 per minute truncates to 0)
            assertEquals(59, newCalc().grossPayCents(59, 60));
        }

        @Test
        void doesNotTruncateOvertimeMultiplier() {
            // 1 * 8 + 1.5 * 1 * 4h = 8 + 6 = 14 (truncating 1.5*1 to 1 gives 12)
            assertEquals(14, newCalc().grossPayCents(1, 720));
        }

        @Test
        void oddRateOvertimeHalfCentRoundsUp() {
            // 7*8 = 56 ; 1.5 * 7 * 1h = 10.5 ; total 66.5 -> 67
            assertEquals(67, newCalc().grossPayCents(7, 540));
        }
    }

    // ---------------------------------------------------------------
    // Large values - intermediate products exceed int range
    // ---------------------------------------------------------------
    @Nested
    @DisplayName("Large values (no intermediate overflow)")
    class LargeValues {

        @Test
        void largeRateFullDay() {
            // 1,000,000 * (8 + 6 + 24) = 38,000,000
            assertEquals(38_000_000, newCalc().grossPayCents(1_000_000, 1440));
        }

        @Test
        void largeRateTenHours() {
            // 8,000,000 + 3,000,000
            assertEquals(11_000_000, newCalc().grossPayCents(1_000_000, 600));
        }

        @Test
        void maxIntRateOneMinute() {
            // 2147483647 / 60 = 35791394.1166 -> 35791394
            assertEquals(35_791_394, newCalc().grossPayCents(Integer.MAX_VALUE, 1));
        }

        @Test
        void maxIntRateOneHour() {
            assertEquals(Integer.MAX_VALUE, newCalc().grossPayCents(Integer.MAX_VALUE, 60));
        }

        @Test
        void maxIntRateZeroMinutes() {
            assertEquals(0, newCalc().grossPayCents(Integer.MAX_VALUE, 0));
        }
    }

    // ---------------------------------------------------------------
    // R5 - validation
    // ---------------------------------------------------------------
    @Nested
    @DisplayName("R5: validation")
    class Validation {

        @ParameterizedTest
        @ValueSource(ints = {0, -1, -2000, Integer.MIN_VALUE})
        void nonPositiveRateThrows(int rate) {
            assertThrows(IllegalArgumentException.class,
                    () -> newCalc().grossPayCents(rate, 60));
        }

        @Test
        void zeroRateWithZeroMinutesStillThrows() {
            assertThrows(IllegalArgumentException.class,
                    () -> newCalc().grossPayCents(0, 0));
        }

        @ParameterizedTest
        @ValueSource(ints = {-1, -60, Integer.MIN_VALUE})
        void negativeMinutesThrows(int minutes) {
            assertThrows(IllegalArgumentException.class,
                    () -> newCalc().grossPayCents(2000, minutes));
        }

        @ParameterizedTest
        @ValueSource(ints = {1441, 1500, 10_000, Integer.MAX_VALUE})
        void minutesAbove1440Throws(int minutes) {
            assertThrows(IllegalArgumentException.class,
                    () -> newCalc().grossPayCents(2000, minutes));
        }

        @Test
        void bothArgumentsInvalidThrows() {
            assertThrows(IllegalArgumentException.class,
                    () -> newCalc().grossPayCents(-1, -1));
        }

        @Test
        void exactly1440IsAllowed() {
            assertEquals(76000, newCalc().grossPayCents(2000, 1440));
        }

        @Test
        void zeroMinutesIsAllowed() {
            assertEquals(0, newCalc().grossPayCents(2000, 0));
        }

        @Test
        void rateOfOneCentIsAllowed() {
            assertEquals(1, newCalc().grossPayCents(1, 60));
        }
    }

    // ---------------------------------------------------------------
    // Statelessness
    // ---------------------------------------------------------------
    @Test
    void repeatedCallsOnSameInstanceAreIndependent() {
        ShiftPayCalculator calc = newCalc();
        assertEquals(19000, calc.grossPayCents(2000, 540));
        assertEquals(76000, calc.grossPayCents(2000, 1440));
        assertEquals(19000, calc.grossPayCents(2000, 540));
        assertThrows(IllegalArgumentException.class, () -> calc.grossPayCents(2000, 1441));
        assertEquals(16000, calc.grossPayCents(2000, 480));
    }
}
```
