Below is a JUnit 5 test class for `LastCallPolicyImpl`. I worked out every expected value by hand from the specification.

How the tests map to the checklist:
- **Requirements:** each test name starts with its requirement ID (R1-R4).
- **Examples:** the spec says 23:59 and 00:00 are `OPEN`, and each has its own exact assertion.
- **Boundaries:** each switch point (11:00, 00:30, 01:00, plus midnight) is tested exactly at the boundary, one minute inside and one minute outside.
- **Invalid input:** the tests use hour -1 and 24, minute -1 and 60, and both values invalid together. Every case must throw `IllegalArgumentException`. The extreme values Integer.MIN_VALUE and Integer.MAX_VALUE are also covered.
- **Special values:** the edges of the valid range (0:00 and 23:59, hour 0 and 23, minute 0 and 59) must not throw.
- **Rounding:** the spec describes no rounding, so this item does not apply.
- **State and sequences:** the spec describes no state. I only check things that follow from it being a plain function of its inputs. Repeated calls give the same result, a rejected call does not change later results, and separate instances agree.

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
    @DisplayName("R1: 11:00 is OPEN (start boundary, inclusive)")
    void r1_elevenOClockExactlyIsOpen() {
        assertEquals(ServiceStatus.OPEN, policy.statusAt(11, 0));
    }

    @Test
    @DisplayName("R1: 11:01 is OPEN (one minute inside start)")
    void r1_oneMinuteAfterOpeningIsOpen() {
        assertEquals(ServiceStatus.OPEN, policy.statusAt(11, 1));
    }

    @Test
    @DisplayName("R1 example: 23:59 is OPEN")
    void r1_example_2359IsOpen() {
        assertEquals(ServiceStatus.OPEN, policy.statusAt(23, 59));
    }

    @Test
    @DisplayName("R1 example: 00:00 is OPEN (window crosses midnight)")
    void r1_example_midnightIsOpen() {
        assertEquals(ServiceStatus.OPEN, policy.statusAt(0, 0));
    }

    @Test
    @DisplayName("R1: 00:01 is OPEN (one minute after midnight)")
    void r1_oneMinuteAfterMidnightIsOpen() {
        assertEquals(ServiceStatus.OPEN, policy.statusAt(0, 1));
    }

    @Test
    @DisplayName("R1: 00:28 is OPEN (one minute inside end)")
    void r1_0028IsOpen() {
        assertEquals(ServiceStatus.OPEN, policy.statusAt(0, 28));
    }

    @Test
    @DisplayName("R1: 00:29 is OPEN (end boundary, inclusive)")
    void r1_0029IsOpen() {
        assertEquals(ServiceStatus.OPEN, policy.statusAt(0, 29));
    }

    @ParameterizedTest(name = "R1: {0}:{1} is OPEN")
    @CsvSource({
            "12, 0",
            "15, 30",
            "18, 45",
            "20, 0",
            "22, 30",
            "23, 0",
            "23, 58"
    })
    void r1_representativeEveningTimesAreOpen(int hour, int minute) {
        assertEquals(ServiceStatus.OPEN, policy.statusAt(hour, minute));
    }

    // ---------------------------------------------------------------
    // R2: LAST_CALL from 00:30 through 00:59
    // ---------------------------------------------------------------

    @Test
    @DisplayName("R2: 00:30 is LAST_CALL (start boundary)")
    void r2_0030IsLastCall() {
        assertEquals(ServiceStatus.LAST_CALL, policy.statusAt(0, 30));
    }

    @Test
    @DisplayName("R2: 00:31 is LAST_CALL (one minute inside start)")
    void r2_0031IsLastCall() {
        assertEquals(ServiceStatus.LAST_CALL, policy.statusAt(0, 31));
    }

    @Test
    @DisplayName("R2: 00:45 is LAST_CALL (middle of window)")
    void r2_0045IsLastCall() {
        assertEquals(ServiceStatus.LAST_CALL, policy.statusAt(0, 45));
    }

    @Test
    @DisplayName("R2: 00:58 is LAST_CALL (one minute inside end)")
    void r2_0058IsLastCall() {
        assertEquals(ServiceStatus.LAST_CALL, policy.statusAt(0, 58));
    }

    @Test
    @DisplayName("R2: 00:59 is LAST_CALL (end boundary, inclusive)")
    void r2_0059IsLastCall() {
        assertEquals(ServiceStatus.LAST_CALL, policy.statusAt(0, 59));
    }

    // ---------------------------------------------------------------
    // R3: CLOSED from 01:00 through 10:59
    // ---------------------------------------------------------------

    @Test
    @DisplayName("R3: 01:00 is CLOSED (start boundary)")
    void r3_0100IsClosed() {
        assertEquals(ServiceStatus.CLOSED, policy.statusAt(1, 0));
    }

    @Test
    @DisplayName("R3: 01:01 is CLOSED (one minute inside start)")
    void r3_0101IsClosed() {
        assertEquals(ServiceStatus.CLOSED, policy.statusAt(1, 1));
    }

    @Test
    @DisplayName("R3: 10:58 is CLOSED (one minute inside end)")
    void r3_1058IsClosed() {
        assertEquals(ServiceStatus.CLOSED, policy.statusAt(10, 58));
    }

    @Test
    @DisplayName("R3: 10:59 is CLOSED (end boundary, one minute before opening)")
    void r3_1059IsClosed() {
        assertEquals(ServiceStatus.CLOSED, policy.statusAt(10, 59));
    }

    @ParameterizedTest(name = "R3: {0}:{1} is CLOSED")
    @CsvSource({
            "1, 30",
            "1, 59",
            "2, 0",
            "3, 15",
            "5, 0",
            "7, 30",
            "9, 59",
            "10, 0"
    })
    void r3_representativeMorningTimesAreClosed(int hour, int minute) {
        assertEquals(ServiceStatus.CLOSED, policy.statusAt(hour, minute));
    }

    // ---------------------------------------------------------------
    // R4: hour must be 0-23, minute 0-59, else IllegalArgumentException
    // ---------------------------------------------------------------

    @Test
    @DisplayName("R4: hour -1 throws IllegalArgumentException")
    void r4_negativeHourThrows() {
        assertThrows(IllegalArgumentException.class, () -> policy.statusAt(-1, 0));
    }

    @Test
    @DisplayName("R4: hour 24 throws IllegalArgumentException")
    void r4_hour24Throws() {
        assertThrows(IllegalArgumentException.class, () -> policy.statusAt(24, 0));
    }

    @Test
    @DisplayName("R4: minute -1 throws IllegalArgumentException")
    void r4_negativeMinuteThrows() {
        assertThrows(IllegalArgumentException.class, () -> policy.statusAt(12, -1));
    }

    @Test
    @DisplayName("R4: minute 60 throws IllegalArgumentException")
    void r4_minute60Throws() {
        assertThrows(IllegalArgumentException.class, () -> policy.statusAt(12, 60));
    }

    @Test
    @DisplayName("R4: 24:00 throws (not treated as midnight)")
    void r4_twentyFourHundredThrows() {
        assertThrows(IllegalArgumentException.class, () -> policy.statusAt(24, 0));
    }

    @Test
    @DisplayName("R4: minute 60 at 00 hour throws (not rolled over to 01:00)")
    void r4_minute60AtMidnightHourThrows() {
        assertThrows(IllegalArgumentException.class, () -> policy.statusAt(0, 60));
    }

    @Test
    @DisplayName("R4: both hour and minute invalid throws")
    void r4_bothInvalidThrows() {
        assertThrows(IllegalArgumentException.class, () -> policy.statusAt(25, 75));
    }

    @ParameterizedTest(name = "R4: statusAt({0}, {1}) throws")
    @CsvSource({
            "-1, -1",
            "-100, 0",
            "100, 0",
            "0, -100",
            "0, 100",
            "23, 60",
            "-1, 59",
            "24, 59"
    })
    void r4_variousInvalidInputsThrow(int hour, int minute) {
        assertThrows(IllegalArgumentException.class, () -> policy.statusAt(hour, minute));
    }

    @Test
    @DisplayName("R4: Integer.MIN_VALUE hour throws")
    void r4_minIntHourThrows() {
        assertThrows(IllegalArgumentException.class, () -> policy.statusAt(Integer.MIN_VALUE, 0));
    }

    @Test
    @DisplayName("R4: Integer.MAX_VALUE hour throws")
    void r4_maxIntHourThrows() {
        assertThrows(IllegalArgumentException.class, () -> policy.statusAt(Integer.MAX_VALUE, 0));
    }

    @Test
    @DisplayName("R4: Integer.MIN_VALUE minute throws")
    void r4_minIntMinuteThrows() {
        assertThrows(IllegalArgumentException.class, () -> policy.statusAt(12, Integer.MIN_VALUE));
    }

    @Test
    @DisplayName("R4: Integer.MAX_VALUE minute throws")
    void r4_maxIntMinuteThrows() {
        assertThrows(IllegalArgumentException.class, () -> policy.statusAt(12, Integer.MAX_VALUE));
    }

    @Test
    @DisplayName("R4: minimum valid input 0:00 does not throw")
    void r4_minimumValidInputAccepted() {
        assertDoesNotThrow(() -> policy.statusAt(0, 0));
    }

    @Test
    @DisplayName("R4: maximum valid input 23:59 does not throw")
    void r4_maximumValidInputAccepted() {
        assertDoesNotThrow(() -> policy.statusAt(23, 59));
    }

    @Test
    @DisplayName("R4: hour 23 with minute 0 does not throw (hour upper bound)")
    void r4_hour23Accepted() {
        assertEquals(ServiceStatus.OPEN, policy.statusAt(23, 0));
    }

    @Test
    @DisplayName("R4: hour 0 with minute 59 does not throw (minute upper bound)")
    void r4_minute59Accepted() {
        assertEquals(ServiceStatus.LAST_CALL, policy.statusAt(0, 59));
    }

    // ---------------------------------------------------------------
    // Sequences / statelessness (follows from statusAt being a function
    // of (hour, minute) only)
    // ---------------------------------------------------------------

    @Test
    @DisplayName("R1-R3: sequence across the night yields correct status at each step")
    void r1r2r3_sequenceAcrossNight() {
        assertEquals(ServiceStatus.CLOSED, policy.statusAt(10, 59));
        assertEquals(ServiceStatus.OPEN, policy.statusAt(11, 0));
        assertEquals(ServiceStatus.OPEN, policy.statusAt(23, 59));
        assertEquals(ServiceStatus.OPEN, policy.statusAt(0, 0));
        assertEquals(ServiceStatus.OPEN, policy.statusAt(0, 29));
        assertEquals(ServiceStatus.LAST_CALL, policy.statusAt(0, 30));
        assertEquals(ServiceStatus.LAST_CALL, policy.statusAt(0, 59));
        assertEquals(ServiceStatus.CLOSED, policy.statusAt(1, 0));
    }

    @Test
    @DisplayName("R1: repeated calls with same input return the same status")
    void r1_repeatedCallsAreConsistent() {
        assertEquals(ServiceStatus.OPEN, policy.statusAt(0, 29));
        assertEquals(ServiceStatus.OPEN, policy.statusAt(0, 29));
        assertEquals(ServiceStatus.OPEN, policy.statusAt(0, 29));
    }

    @Test
    @DisplayName("R4: a rejected call does not affect subsequent valid calls")
    void r4_rejectedCallDoesNotAffectLaterCalls() {
        assertEquals(ServiceStatus.LAST_CALL, policy.statusAt(0, 30));
        assertThrows(IllegalArgumentException.class, () -> policy.statusAt(24, 0));
        assertEquals(ServiceStatus.LAST_CALL, policy.statusAt(0, 30));
        assertThrows(IllegalArgumentException.class, () -> policy.statusAt(0, 60));
        assertEquals(ServiceStatus.CLOSED, policy.statusAt(1, 0));
        assertEquals(ServiceStatus.OPEN, policy.statusAt(11, 0));
    }

    @Test
    @DisplayName("R1-R3: separate instances agree")
    void r1r2r3_separateInstancesAgree() {
        LastCallPolicyImpl other = new LastCallPolicyImpl();
        assertEquals(policy.statusAt(0, 29), other.statusAt(0, 29));
        assertEquals(policy.statusAt(0, 30), other.statusAt(0, 30));
        assertEquals(policy.statusAt(1, 0), other.statusAt(1, 0));
        assertEquals(policy.statusAt(11, 0), other.statusAt(11, 0));
    }

    @Test
    @DisplayName("R1/R2/R3: implements LastCallPolicy interface")
    void implementsInterface() {
        LastCallPolicy asInterface = new LastCallPolicyImpl();
        assertEquals(ServiceStatus.OPEN, asInterface.statusAt(11, 0));
        assertEquals(ServiceStatus.LAST_CALL, asInterface.statusAt(0, 30));
        assertEquals(ServiceStatus.CLOSED, asInterface.statusAt(1, 0));
    }
}
```
