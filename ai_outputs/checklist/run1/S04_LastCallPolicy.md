Here is a JUnit 5 test class for `LastCallPolicyImpl`. I worked out every expected value by hand from the specification.

How the checklist maps to the tests:
- **Requirements:** each test name starts with its requirement ID (R1 to R4).
- **Examples:** the spec says 23:59 and 00:00 are `OPEN`, and both are asserted exactly.
- **Boundaries:** each transition is tested at the boundary, one step before it and one step after it:
  - 10:59 / 11:00 / 11:01 (CLOSED to OPEN)
  - 23:59 / 00:00 / 00:01 (midnight crossing)
  - 00:28 / 00:29 / 00:30 / 00:31 (OPEN to LAST_CALL)
  - 00:58 / 00:59 / 01:00 / 01:01 (LAST_CALL to CLOSED)
- **Invalid input:** hours -1 and 24, minutes -1 and 60, plus the `Integer.MIN_VALUE` / `Integer.MAX_VALUE` extremes. Each must throw `IllegalArgumentException`. There are also checks that the valid edges (0 and 23 for hours, 0 and 59 for minutes) do not throw.
- **Rounding:** not applicable, since the spec has no rounding.
- **State:** the spec gives the class no state, so there is one test that repeated calls (including after a rejected call) give the same results.
- **Whole-day check:** a final test checks all 1,440 valid minutes of the day against the three ranges.

```java
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;

import static org.junit.jupiter.api.Assertions.assertDoesNotThrow;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

class LastCallPolicyTest {

    private LastCallPolicyImpl policy;

    @BeforeEach
    void setUp() {
        policy = new LastCallPolicyImpl();
    }

    // ---------------------------------------------------------------
    // R1: OPEN from 11:00 (inclusive) through 00:29, crossing midnight
    // ---------------------------------------------------------------

    @Test
    @DisplayName("R1: 11:00 is exactly the opening boundary -> OPEN")
    void r1_openingBoundary_1100_isOpen() {
        assertEquals(ServiceStatus.OPEN, policy.statusAt(11, 0));
    }

    @Test
    @DisplayName("R1: 11:01 one minute after opening -> OPEN")
    void r1_oneMinuteAfterOpening_1101_isOpen() {
        assertEquals(ServiceStatus.OPEN, policy.statusAt(11, 1));
    }

    @Test
    @DisplayName("R1: 23:59 (spec example) -> OPEN")
    void r1_specExample_2359_isOpen() {
        assertEquals(ServiceStatus.OPEN, policy.statusAt(23, 59));
    }

    @Test
    @DisplayName("R1: 00:00 midnight (spec example) -> OPEN")
    void r1_specExample_midnight_0000_isOpen() {
        assertEquals(ServiceStatus.OPEN, policy.statusAt(0, 0));
    }

    @Test
    @DisplayName("R1: 00:01 just after midnight -> OPEN")
    void r1_justAfterMidnight_0001_isOpen() {
        assertEquals(ServiceStatus.OPEN, policy.statusAt(0, 1));
    }

    @Test
    @DisplayName("R1: 00:28 one minute before last OPEN minute -> OPEN")
    void r1_0028_isOpen() {
        assertEquals(ServiceStatus.OPEN, policy.statusAt(0, 28));
    }

    @Test
    @DisplayName("R1: 00:29 last OPEN minute -> OPEN")
    void r1_lastOpenMinute_0029_isOpen() {
        assertEquals(ServiceStatus.OPEN, policy.statusAt(0, 29));
    }

    @ParameterizedTest(name = "R1: {0}:{1} -> OPEN")
    @CsvSource({
            "12, 0",
            "15, 30",
            "18, 45",
            "20, 0",
            "22, 59",
            "23, 0",
            "23, 30"
    })
    void r1_typicalEveningTimes_areOpen(int hour, int minute) {
        assertEquals(ServiceStatus.OPEN, policy.statusAt(hour, minute));
    }

    // ---------------------------------------------------------------
    // R2: LAST_CALL from 00:30 through 00:59
    // ---------------------------------------------------------------

    @Test
    @DisplayName("R2: 00:30 first LAST_CALL minute -> LAST_CALL")
    void r2_firstLastCallMinute_0030_isLastCall() {
        assertEquals(ServiceStatus.LAST_CALL, policy.statusAt(0, 30));
    }

    @Test
    @DisplayName("R2: 00:31 one minute into LAST_CALL -> LAST_CALL")
    void r2_0031_isLastCall() {
        assertEquals(ServiceStatus.LAST_CALL, policy.statusAt(0, 31));
    }

    @Test
    @DisplayName("R2: 00:45 middle of LAST_CALL window -> LAST_CALL")
    void r2_middle_0045_isLastCall() {
        assertEquals(ServiceStatus.LAST_CALL, policy.statusAt(0, 45));
    }

    @Test
    @DisplayName("R2: 00:58 one minute before end of LAST_CALL -> LAST_CALL")
    void r2_0058_isLastCall() {
        assertEquals(ServiceStatus.LAST_CALL, policy.statusAt(0, 58));
    }

    @Test
    @DisplayName("R2: 00:59 last LAST_CALL minute -> LAST_CALL")
    void r2_lastLastCallMinute_0059_isLastCall() {
        assertEquals(ServiceStatus.LAST_CALL, policy.statusAt(0, 59));
    }

    // ---------------------------------------------------------------
    // R3: CLOSED from 01:00 through 10:59
    // ---------------------------------------------------------------

    @Test
    @DisplayName("R3: 01:00 first CLOSED minute -> CLOSED")
    void r3_firstClosedMinute_0100_isClosed() {
        assertEquals(ServiceStatus.CLOSED, policy.statusAt(1, 0));
    }

    @Test
    @DisplayName("R3: 01:01 one minute after closing -> CLOSED")
    void r3_0101_isClosed() {
        assertEquals(ServiceStatus.CLOSED, policy.statusAt(1, 1));
    }

    @Test
    @DisplayName("R3: 10:58 -> CLOSED")
    void r3_1058_isClosed() {
        assertEquals(ServiceStatus.CLOSED, policy.statusAt(10, 58));
    }

    @Test
    @DisplayName("R3: 10:59 last CLOSED minute before opening -> CLOSED")
    void r3_lastClosedMinute_1059_isClosed() {
        assertEquals(ServiceStatus.CLOSED, policy.statusAt(10, 59));
    }

    @Test
    @DisplayName("R3: 10:00 (hour boundary, minute 0) -> CLOSED")
    void r3_1000_isClosed() {
        assertEquals(ServiceStatus.CLOSED, policy.statusAt(10, 0));
    }

    @ParameterizedTest(name = "R3: {0}:{1} -> CLOSED")
    @CsvSource({
            "1, 30",
            "1, 59",
            "2, 0",
            "3, 15",
            "5, 0",
            "6, 59",
            "8, 30",
            "9, 59"
    })
    void r3_earlyMorningTimes_areClosed(int hour, int minute) {
        assertEquals(ServiceStatus.CLOSED, policy.statusAt(hour, minute));
    }

    // ---------------------------------------------------------------
    // R4: hour must be 0-23, minute 0-59; otherwise IllegalArgumentException
    // ---------------------------------------------------------------

    @Test
    @DisplayName("R4: hour -1 (one below minimum) throws IllegalArgumentException")
    void r4_hourMinusOne_throws() {
        assertThrows(IllegalArgumentException.class, () -> policy.statusAt(-1, 0));
    }

    @Test
    @DisplayName("R4: hour 24 (one above maximum) throws IllegalArgumentException")
    void r4_hour24_throws() {
        assertThrows(IllegalArgumentException.class, () -> policy.statusAt(24, 0));
    }

    @Test
    @DisplayName("R4: minute -1 (one below minimum) throws IllegalArgumentException")
    void r4_minuteMinusOne_throws() {
        assertThrows(IllegalArgumentException.class, () -> policy.statusAt(12, -1));
    }

    @Test
    @DisplayName("R4: minute 60 (one above maximum) throws IllegalArgumentException")
    void r4_minute60_throws() {
        assertThrows(IllegalArgumentException.class, () -> policy.statusAt(12, 60));
    }

    @Test
    @DisplayName("R4: hour 24 with minute 0 is not treated as midnight -> throws")
    void r4_hour24Minute0_notMidnight_throws() {
        assertThrows(IllegalArgumentException.class, () -> policy.statusAt(24, 0));
    }

    @Test
    @DisplayName("R4: minute 60 at 00 hour is not rolled over to 01:00 -> throws")
    void r4_minute60AtHour0_notRolledOver_throws() {
        assertThrows(IllegalArgumentException.class, () -> policy.statusAt(0, 60));
    }

    @Test
    @DisplayName("R4: both hour and minute invalid throws IllegalArgumentException")
    void r4_bothInvalid_throws() {
        assertThrows(IllegalArgumentException.class, () -> policy.statusAt(25, 61));
    }

    @ParameterizedTest(name = "R4: statusAt({0}, {1}) throws")
    @CsvSource({
            "-2147483648, 0",
            "2147483647, 0",
            "0, -2147483648",
            "0, 2147483647",
            "-5, 30",
            "100, 30",
            "23, 99",
            "11, -30",
            "-1, -1",
            "24, 60"
    })
    void r4_outOfRangeValues_throw(int hour, int minute) {
        assertThrows(IllegalArgumentException.class, () -> policy.statusAt(hour, minute));
    }

    @Test
    @DisplayName("R4: hour 0 (minimum valid) does not throw")
    void r4_hourZero_isValid() {
        assertDoesNotThrow(() -> policy.statusAt(0, 15));
    }

    @Test
    @DisplayName("R4: hour 23 (maximum valid) does not throw")
    void r4_hour23_isValid() {
        assertDoesNotThrow(() -> policy.statusAt(23, 15));
    }

    @Test
    @DisplayName("R4: minute 0 (minimum valid) does not throw")
    void r4_minuteZero_isValid() {
        assertDoesNotThrow(() -> policy.statusAt(5, 0));
    }

    @Test
    @DisplayName("R4: minute 59 (maximum valid) does not throw")
    void r4_minute59_isValid() {
        assertDoesNotThrow(() -> policy.statusAt(5, 59));
    }

    // ---------------------------------------------------------------
    // Sequences / statelessness (R1-R4)
    // ---------------------------------------------------------------

    @Test
    @DisplayName("R1-R4: repeated calls and a rejected call do not change later results")
    void sequence_rejectedCallDoesNotAffectSubsequentResults() {
        assertEquals(ServiceStatus.OPEN, policy.statusAt(0, 29));
        assertEquals(ServiceStatus.LAST_CALL, policy.statusAt(0, 30));
        assertThrows(IllegalArgumentException.class, () -> policy.statusAt(24, 0));
        assertEquals(ServiceStatus.LAST_CALL, policy.statusAt(0, 30));
        assertEquals(ServiceStatus.CLOSED, policy.statusAt(1, 0));
        assertThrows(IllegalArgumentException.class, () -> policy.statusAt(0, 60));
        assertEquals(ServiceStatus.CLOSED, policy.statusAt(10, 59));
        assertEquals(ServiceStatus.OPEN, policy.statusAt(11, 0));
        assertEquals(ServiceStatus.OPEN, policy.statusAt(11, 0));
    }

    @Test
    @DisplayName("R1-R3: separate instances give the same answer")
    void separateInstances_giveSameResult() {
        LastCallPolicyImpl other = new LastCallPolicyImpl();
        assertEquals(policy.statusAt(0, 45), other.statusAt(0, 45));
        assertEquals(ServiceStatus.LAST_CALL, other.statusAt(0, 45));
    }

    // ---------------------------------------------------------------
    // Exhaustive check over every valid minute of the day (R1-R3)
    // ---------------------------------------------------------------

    @Test
    @DisplayName("R1-R3: every minute of the day maps to the correct status")
    void allValidMinutes_matchSpecification() {
        for (int hour = 0; hour <= 23; hour++) {
            for (int minute = 0; minute <= 59; minute++) {
                ServiceStatus expected;
                if (hour == 0 && minute <= 29) {
                    expected = ServiceStatus.OPEN;          // R1 (after midnight part)
                } else if (hour == 0) {
                    expected = ServiceStatus.LAST_CALL;     // R2: 00:30-00:59
                } else if (hour <= 10) {
                    expected = ServiceStatus.CLOSED;        // R3: 01:00-10:59
                } else {
                    expected = ServiceStatus.OPEN;          // R1: 11:00-23:59
                }
                assertEquals(expected, policy.statusAt(hour, minute),
                        "Wrong status at " + hour + ":" + minute);
            }
        }
    }
}
```
