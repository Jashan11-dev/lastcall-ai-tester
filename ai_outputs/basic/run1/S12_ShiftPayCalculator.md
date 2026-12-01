Here is a JUnit 5 test suite for `ShiftPayCalculatorImpl`. It covers each pay band and the edges between them (0, 480, 481, 720, 721, 1440 minutes), rounding once at the end with exact halves going up, catching an implementation that rounds or truncates the 1.5x rate too early, int overflow when the rate is large, and every input that must be rejected.

Expected values are worked out as exact fractions: pay = (2·rate·band1 + 3·rate·band2 + 4·rate·band3) / 120, rounded half up once at the end.

```java
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Nested;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;
import org.junit.jupiter.params.provider.ValueSource;

class ShiftPayCalculatorTest {

    private ShiftPayCalculator calc;

    @BeforeEach
    void setUp() {
        calc = new ShiftPayCalculatorImpl();
    }

    /** Reference oracle: exact arithmetic in 1/120ths of a cent, rounded half up once. */
    private static long expected(long rate, long minutes) {
        long b1 = Math.min(minutes, 480);
        long b2 = Math.max(0, Math.min(minutes, 720) - 480);
        long b3 = Math.max(0, minutes - 720);
        long numerator = 2 * rate * b1 + 3 * rate * b2 + 4 * rate * b3; // over 120
        return (numerator * 2 + 120) / 240; // floor(n/120 + 1/2), n >= 0
    }

    @Nested
    @DisplayName("R1 - regular band (first 480 minutes)")
    class RegularBand {

        @Test
        void zeroMinutesPaysZero() {
            assertEquals(0, calc.grossPayCents(2000, 0));
        }

        @Test
        void exactlyEightHours() {
            assertEquals(16000, calc.grossPayCents(2000, 480));
        }

        @Test
        void oneHour() {
            assertEquals(2000, calc.grossPayCents(2000, 60));
        }

        @Test
        void fourHoursOddRate() {
            assertEquals(4 * 1537, calc.grossPayCents(1537, 240));
        }

        @Test
        void oneMinuteRoundsDown() {
            // 2000/60 = 33.333...
            assertEquals(33, calc.grossPayCents(2000, 1));
        }

        @Test
        void twoMinutesRoundsUp() {
            // 4000/60 = 66.666...
            assertEquals(67, calc.grossPayCents(2000, 2));
        }

        @Test
        void minimumRateFullRegularBand() {
            assertEquals(8, calc.grossPayCents(1, 480));
        }
    }

    @Nested
    @DisplayName("R2 - time-and-a-half band (minutes 481..720)")
    class OvertimeBand {

        @Test
        void specExample540Minutes() {
            assertEquals(19000, calc.grossPayCents(2000, 540));
        }

        @Test
        void firstOvertimeMinute() {
            // 16000 + 3000/60 = 16050
            assertEquals(16050, calc.grossPayCents(2000, 481));
        }

        @Test
        void exactlyTwelveHours() {
            // 16000 + 1.5 * 2000 * 4 = 28000
            assertEquals(28000, calc.grossPayCents(2000, 720));
        }

        @Test
        void halfRateNotTruncatedForOddRate() {
            // 3*8 = 24, plus 1.5*3*1 = 4.5 -> 28.5 -> 29
            assertEquals(29, calc.grossPayCents(3, 540));
        }

        @Test
        void overtimeRateNotRoundedToWholeCentPerHour() {
            // rate 1: 8 + 1.5*4 = 14 (not 8 + 2*4 = 16, not 8 + 1*4 = 12)
            assertEquals(14, calc.grossPayCents(1, 720));
        }

        @Test
        void exactHalfInOvertimeRoundsUp() {
            // 15992 + 1.5*1999*20/60 = 15992 + 999.5 = 16991.5 -> 16992
            assertEquals(16992, calc.grossPayCents(1999, 500));
        }
    }

    @Nested
    @DisplayName("R3 - double-time band (minutes > 720)")
    class DoubleTimeBand {

        @Test
        void firstDoubleTimeMinute() {
            // 28000 + 4000/60 = 28066.666... -> 28067
            assertEquals(28067, calc.grossPayCents(2000, 721));
        }

        @Test
        void thirteenHours() {
            // 28000 + 2*2000*1 = 32000
            assertEquals(32000, calc.grossPayCents(2000, 780));
        }

        @Test
        void fullDay() {
            // 16000 + 12000 + 4000*12 = 76000
            assertEquals(76000, calc.grossPayCents(2000, 1440));
        }

        @Test
        void oddRateFewDoubleTimeMinutes() {
            // 12296 + 9222 + 2*1537*5/60 (256.1667) = 21774.1667 -> 21774
            assertEquals(21774, calc.grossPayCents(1537, 725));
        }

        @Test
        void exactHalfInDoubleTimeRoundsUp() {
            // rate 1: 8 + 6 + 2*15/60 = 14.5 -> 15
            assertEquals(15, calc.grossPayCents(1, 735));
        }
    }

    @Nested
    @DisplayName("R4 - exact calculation, single half-up rounding")
    class Rounding {

        @Test
        void exactHalfRoundsUpRegular() {
            // 30 * 1 / 60 = 0.5 -> 1
            assertEquals(1, calc.grossPayCents(30, 1));
        }

        @Test
        void exactHalfRoundsUpMinimumRate() {
            // 1 * 30 / 60 = 0.5 -> 1 (integer division would give 0)
            assertEquals(1, calc.grossPayCents(1, 30));
        }

        @Test
        void justBelowHalfRoundsDown() {
            // 29/60 = 0.4833
            assertEquals(0, calc.grossPayCents(1, 29));
        }

        @Test
        void justAboveHalfRoundsUp() {
            // 31/60 = 0.5167
            assertEquals(1, calc.grossPayCents(1, 31));
        }

        @Test
        void oneAndAHalfRoundsUpNotBankers() {
            // 9 * 10 / 60 = 1.5 -> 2
            assertEquals(2, calc.grossPayCents(9, 10));
        }

        @Test
        void twoAndAHalfRoundsUpNotBankers() {
            // 15 * 10 / 60 = 2.5 -> 3 (banker's rounding would give 2)
            assertEquals(3, calc.grossPayCents(15, 10));
        }

        @Test
        void belowHalfRoundsDown() {
            // 7 * 10 / 60 = 1.1667 -> 1
            assertEquals(1, calc.grossPayCents(7, 10));
        }

        @ParameterizedTest(name = "rate={0}, minutes={1} -> {2}")
        @CsvSource({
            "2000, 0, 0",
            "2000, 480, 16000",
            "2000, 481, 16050",
            "2000, 540, 19000",
            "2000, 720, 28000",
            "2000, 721, 28067",
            "2000, 1440, 76000",
            "1, 1440, 38",
            "1, 1, 0",
            "1, 1439, 38",
            "1999, 500, 16992",
            "1537, 725, 21774",
            "1650, 600, 18150"
        })
        void tableOfKnownValues(int rate, int minutes, int expectedCents) {
            assertEquals(expectedCents, calc.grossPayCents(rate, minutes));
        }

        @Test
        void matchesExactOracleForManyInputs() {
            int[] rates = {1, 2, 3, 7, 9, 15, 29, 30, 59, 61, 999, 1537, 1650, 1999, 2000, 2549};
            for (int rate : rates) {
                for (int m = 0; m <= 1440; m++) {
                    assertEquals(expected(rate, m), calc.grossPayCents(rate, m),
                            "rate=" + rate + ", minutes=" + m);
                }
            }
        }

        @Test
        void payIsNonDecreasingInMinutes() {
            int prev = calc.grossPayCents(1750, 0);
            for (int m = 1; m <= 1440; m++) {
                int cur = calc.grossPayCents(1750, m);
                assertTrue(cur >= prev, "pay decreased at minute " + m);
                prev = cur;
            }
        }
    }

    @Nested
    @DisplayName("Large values / no overflow")
    class LargeValues {

        @Test
        void largeRateFullDayDoesNotOverflow() {
            // 8*1_000_000 + 6*1_000_000 + 24*1_000_000 = 38_000_000
            assertEquals(38_000_000, calc.grossPayCents(1_000_000, 1440));
        }

        @Test
        void largeRateMatchesOracle() {
            int rate = 5_000_000;
            assertEquals(expected(rate, 1440), calc.grossPayCents(rate, 1440));
            assertEquals(expected(rate, 721), calc.grossPayCents(rate, 721));
            assertEquals(expected(rate, 1), calc.grossPayCents(rate, 1));
        }
    }

    @Nested
    @DisplayName("R5 - input validation")
    class Validation {

        @ParameterizedTest
        @ValueSource(ints = {0, -1, -2000, Integer.MIN_VALUE})
        void nonPositiveRateThrows(int rate) {
            assertThrows(IllegalArgumentException.class, () -> calc.grossPayCents(rate, 480));
        }

        @Test
        void zeroRateWithZeroMinutesStillThrows() {
            assertThrows(IllegalArgumentException.class, () -> calc.grossPayCents(0, 0));
        }

        @ParameterizedTest
        @ValueSource(ints = {-1, -60, -1440, Integer.MIN_VALUE})
        void negativeMinutesThrows(int minutes) {
            assertThrows(IllegalArgumentException.class, () -> calc.grossPayCents(2000, minutes));
        }

        @ParameterizedTest
        @ValueSource(ints = {1441, 1500, 10_000, Integer.MAX_VALUE})
        void minutesOverOneDayThrows(int minutes) {
            assertThrows(IllegalArgumentException.class, () -> calc.grossPayCents(2000, minutes));
        }

        @Test
        void bothInvalidThrows() {
            assertThrows(IllegalArgumentException.class, () -> calc.grossPayCents(-5, -5));
        }

        @Test
        void boundaryValuesAccepted() {
            assertEquals(0, calc.grossPayCents(1, 0));
            assertEquals(38, calc.grossPayCents(1, 1440));
        }
    }
}
```

Notes:
- `matchesExactOracleForManyInputs` checks every minute from 0 to 1440 for several rates against an exact integer reference. It catches the usual mistakes: truncating instead of rounding, rounding each band separately, rounding the 1.5x rate too early, and banker's rounding.
- The spec doesn't say anything about overflow. The `LargeValues` tests assume the implementation should give the right answer whenever the result fits in an `int`, even if a naive calculation would overflow along the way.
