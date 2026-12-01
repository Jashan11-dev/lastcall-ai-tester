I worked out every expected value by hand from the specification. Pay comes from three bands. With `a` minutes in band 1 (0 to 480), `b` minutes in band 2 (481 to 720) and `c` minutes in band 3 (721 to 1440), the exact pay is:

pay = rate·a/60 + 1.5·rate·b/60 + 2·rate·c/60 = rate·(2a + 3b + 4c) / 120

This is rounded once to the nearest cent, with exact halves rounding up.

Some points about the expected values:
- **Only the last band can have a fraction.** For integer rates and whole minutes, every full band before it is always a whole number of cents. Rounding once and rounding per band therefore give the same result, so a test cannot tell them apart. The rounding tests use exact halves (x.5) and values just above and below them, placed in each band. That way, "half up" gives a different answer from banker's rounding, rounding down, and truncating the per-minute rate.
- **No largest rate is given in the specification.** The tests stay with ordinary rates and do not test overflow.

```java
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;
import org.junit.jupiter.params.provider.ValueSource;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

class ShiftPayCalculatorTest {

    private ShiftPayCalculator newCalc() {
        return new ShiftPayCalculatorImpl();
    }

    // ---------------------------------------------------------------
    // R4 - specification example
    // ---------------------------------------------------------------

    @Test
    @DisplayName("R4 example: rate 2000, 540 minutes -> 19000")
    void r4_specExample_rate2000_540Minutes_is19000() {
        assertEquals(19000, newCalc().grossPayCents(2000, 540));
    }

    // ---------------------------------------------------------------
    // R1 - first 480 minutes at regular rate
    // ---------------------------------------------------------------

    @Test
    void r1_oneHourAtRegularRate() {
        assertEquals(2000, newCalc().grossPayCents(2000, 60));
    }

    @Test
    void r1_fourHoursAtRegularRate() {
        assertEquals(8000, newCalc().grossPayCents(2000, 240));
    }

    @Test
    void r1_boundary_exactly480Minutes_allRegular() {
        // 2000 * 480 / 60 = 16000
        assertEquals(16000, newCalc().grossPayCents(2000, 480));
    }

    @Test
    void r1_boundary_479Minutes_oneStepInside() {
        // 2000 * 479 / 60 = 15966.666... -> 15967
        assertEquals(15967, newCalc().grossPayCents(2000, 479));
    }

    @Test
    void r1_singleMinuteAtRegularRate() {
        // 2000 / 60 = 33.333... -> 33
        assertEquals(33, newCalc().grossPayCents(2000, 1));
    }

    @Test
    void r1_regularRateNotTruncatedPerMinute() {
        // Exact: 2000 * 480 / 60 = 16000 (a truncated per-minute rate of 33 would give 15840)
        assertEquals(16000, newCalc().grossPayCents(2000, 480));
        // 1999 * 240 / 60 = 7996
        assertEquals(7996, newCalc().grossPayCents(1999, 240));
    }

    // ---------------------------------------------------------------
    // R2 - minutes 481..720 at 1.5x
    // ---------------------------------------------------------------

    @Test
    void r2_boundary_481Minutes_oneStepOutsideRegular_firstOvertimeMinute() {
        // 16000 + 1.5 * 2000 * 1 / 60 = 16000 + 50 = 16050
        assertEquals(16050, newCalc().grossPayCents(2000, 481));
    }

    @Test
    void r2_tenHours() {
        // 8 * 1500 + 2 * 2250 = 12000 + 4500 = 16500
        assertEquals(16500, newCalc().grossPayCents(1500, 600));
    }

    @Test
    void r2_boundary_exactly720Minutes_allOf_band2_atTimeAndHalf() {
        // 16000 + 1.5 * 2000 * 4 = 16000 + 12000 = 28000
        assertEquals(28000, newCalc().grossPayCents(2000, 720));
    }

    @Test
    void r2_boundary_719Minutes_oneStepInside() {
        // 16000 + 3000 * 239 / 60 = 16000 + 11950 = 27950
        assertEquals(27950, newCalc().grossPayCents(2000, 719));
    }

    @Test
    void r2_oddRateWithFractionalResultRoundsDown() {
        // 1717 * (960 + 195) / 120 = 1983135 / 120 = 16526.125 -> 16526
        assertEquals(16526, newCalc().grossPayCents(1717, 545));
    }

    // ---------------------------------------------------------------
    // R3 - minutes over 720 at 2x
    // ---------------------------------------------------------------

    @Test
    void r3_boundary_721Minutes_firstDoubleTimeMinute() {
        // 28000 + 2 * 2000 / 60 = 28000 + 66.666... = 28066.666... -> 28067
        assertEquals(28067, newCalc().grossPayCents(2000, 721));
    }

    @Test
    void r3_fourteenHours() {
        // 28000 + 2 * 2000 * 2 = 28000 + 8000 = 36000
        assertEquals(36000, newCalc().grossPayCents(2000, 840));
    }

    @Test
    void r3_maximum_1440Minutes() {
        // 28000 + 2 * 2000 * 12 = 28000 + 48000 = 76000
        assertEquals(76000, newCalc().grossPayCents(2000, 1440));
    }

    @Test
    void r3_boundary_1439Minutes_oneStepInsideMaximum() {
        // 2000 * (960 + 720 + 2876) / 120 = 9112000 / 120 = 75933.33... -> 75933
        assertEquals(75933, newCalc().grossPayCents(2000, 1439));
    }

    @Test
    void r3_minimumRate_maximumMinutes() {
        // 1 * (960 + 720 + 2880) / 120 = 4560 / 120 = 38
        assertEquals(38, newCalc().grossPayCents(1, 1440));
    }

    // ---------------------------------------------------------------
    // R4 - exact calculation, single rounding, half up
    // ---------------------------------------------------------------

    @Test
    void r4_band1_exactHalfRoundsUp() {
        // 1 * 30 / 60 = 0.5 -> 1
        assertEquals(1, newCalc().grossPayCents(1, 30));
    }

    @Test
    void r4_band1_justBelowHalfRoundsDown() {
        // 1 * 29 / 60 = 0.4833 -> 0
        assertEquals(0, newCalc().grossPayCents(1, 29));
    }

    @Test
    void r4_band1_justAboveHalfRoundsUp() {
        // 1 * 31 / 60 = 0.5167 -> 1
        assertEquals(1, newCalc().grossPayCents(1, 31));
    }

    @Test
    void r4_band1_oddHalfRoundsUp() {
        // 1 * 150 / 60 = 2.5 -> 3 (banker's rounding would give 2)
        assertEquals(3, newCalc().grossPayCents(1, 150));
    }

    @Test
    void r4_band1_tinyFractionRoundsToZero() {
        // 1 * 1 / 60 = 0.0167 -> 0
        assertEquals(0, newCalc().grossPayCents(1, 1));
    }

    @Test
    void r4_band2_exactHalfRoundsUp() {
        // 1 * (960 + 60) / 120 = 8.5 -> 9 (banker's rounding would give 8)
        assertEquals(9, newCalc().grossPayCents(1, 500));
    }

    @Test
    void r4_band2_justBelowHalfRoundsDown() {
        // 1 * (960 + 57) / 120 = 8.475 -> 8
        assertEquals(8, newCalc().grossPayCents(1, 499));
    }

    @Test
    void r4_band2_justAboveHalfRoundsUp() {
        // 1 * (960 + 63) / 120 = 8.525 -> 9
        assertEquals(9, newCalc().grossPayCents(1, 501));
    }

    @Test
    void r4_band2_fractionQuarterRoundsUpWhenAboveHalf() {
        // 1 * (960 + 90) / 120 = 8.75 -> 9
        assertEquals(9, newCalc().grossPayCents(1, 510));
    }

    @Test
    void r4_band3_exactHalfRoundsUp() {
        // 1 * (960 + 720 + 60) / 120 = 14.5 -> 15 (banker's rounding would give 14)
        assertEquals(15, newCalc().grossPayCents(1, 735));
    }

    @Test
    void r4_band3_justBelowHalfRoundsDown() {
        // 1 * (1680 + 56) / 120 = 14.4667 -> 14
        assertEquals(14, newCalc().grossPayCents(1, 734));
    }

    @Test
    void r4_band3_justAboveHalfRoundsUp() {
        // 1 * (1680 + 64) / 120 = 14.5333 -> 15
        assertEquals(15, newCalc().grossPayCents(1, 736));
    }

    @Test
    void r4_resultIsNotTruncatedWhenFractionAboveHalf() {
        // 2000 * 479 / 60 = 15966.666... -> 15967 (truncation would give 15966)
        assertEquals(15967, newCalc().grossPayCents(2000, 479));
    }

    // ---------------------------------------------------------------
    // R5 - validation and zero minutes
    // ---------------------------------------------------------------

    @Test
    void r5_zeroMinutesPaysZero() {
        assertEquals(0, newCalc().grossPayCents(2000, 0));
    }

    @Test
    void r5_zeroMinutesWithMinimumRatePaysZero() {
        assertEquals(0, newCalc().grossPayCents(1, 0));
    }

    @Test
    void r5_minimumValidRate_isAccepted() {
        // 1 * 60 / 60 = 1
        assertEquals(1, newCalc().grossPayCents(1, 60));
    }

    @Test
    void r5_zeroRateThrows() {
        assertThrows(IllegalArgumentException.class, () -> newCalc().grossPayCents(0, 480));
    }

    @Test
    void r5_zeroRateWithZeroMinutesThrows() {
        assertThrows(IllegalArgumentException.class, () -> newCalc().grossPayCents(0, 0));
    }

    @ParameterizedTest
    @ValueSource(ints = {-1, -2000, Integer.MIN_VALUE})
    void r5_negativeRateThrows(int rate) {
        assertThrows(IllegalArgumentException.class, () -> newCalc().grossPayCents(rate, 480));
    }

    @ParameterizedTest
    @ValueSource(ints = {-1, -60, Integer.MIN_VALUE})
    void r5_negativeMinutesThrows(int minutes) {
        assertThrows(IllegalArgumentException.class, () -> newCalc().grossPayCents(2000, minutes));
    }

    @Test
    void r5_boundary_1441MinutesThrows() {
        assertThrows(IllegalArgumentException.class, () -> newCalc().grossPayCents(2000, 1441));
    }

    @ParameterizedTest
    @ValueSource(ints = {1500, 2880, Integer.MAX_VALUE})
    void r5_minutesWellAboveMaximumThrows(int minutes) {
        assertThrows(IllegalArgumentException.class, () -> newCalc().grossPayCents(2000, minutes));
    }

    @Test
    void r5_boundary_1440MinutesIsAccepted() {
        assertEquals(76000, newCalc().grossPayCents(2000, 1440));
    }

    @Test
    void r5_invalidRateAndInvalidMinutesThrows() {
        assertThrows(IllegalArgumentException.class, () -> newCalc().grossPayCents(-1, -1));
    }

    // ---------------------------------------------------------------
    // Table of boundary values across all bands (rate 2000)
    // ---------------------------------------------------------------

    @ParameterizedTest(name = "R1-R4: rate 2000, {0} minutes -> {1}")
    @CsvSource({
            "0, 0",
            "1, 33",
            "479, 15967",
            "480, 16000",
            "481, 16050",
            "540, 19000",
            "719, 27950",
            "720, 28000",
            "721, 28067",
            "1439, 75933",
            "1440, 76000"
    })
    void r1to4_boundaryTable_rate2000(int minutes, int expected) {
        assertEquals(expected, newCalc().grossPayCents(2000, minutes));
    }

    // ---------------------------------------------------------------
    // Sequences: calculator should not carry state between calls
    // ---------------------------------------------------------------

    @Test
    void sequence_repeatedCallsGiveSameResult() {
        ShiftPayCalculator calc = newCalc();
        assertEquals(19000, calc.grossPayCents(2000, 540));
        assertEquals(19000, calc.grossPayCents(2000, 540));
    }

    @Test
    void sequence_differentCallsDoNotAffectEachOther() {
        ShiftPayCalculator calc = newCalc();
        assertEquals(76000, calc.grossPayCents(2000, 1440));
        assertEquals(0, calc.grossPayCents(2000, 0));
        assertEquals(16000, calc.grossPayCents(2000, 480));
    }

    @Test
    void sequence_validCallAfterRejectedCallStillWorks() {
        ShiftPayCalculator calc = newCalc();
        assertThrows(IllegalArgumentException.class, () -> calc.grossPayCents(2000, 1441));
        assertEquals(19000, calc.grossPayCents(2000, 540));
        assertThrows(IllegalArgumentException.class, () -> calc.grossPayCents(0, 540));
        assertEquals(28000, calc.grossPayCents(2000, 720));
    }
}
```
