Here is a JUnit 5 test suite for `LastCallPolicyImpl`. It checks each requirement at its boundaries: the start and end of every status window, the times on either side of each boundary, the midnight crossing, and invalid input.

```java
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Nested;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertThrows;

class LastCallPolicyTest {

    private LastCallPolicy policy;

    @BeforeEach
    void setUp() {
        policy = new LastCallPolicyImpl();
    }

    @Nested
    @DisplayName("R1: OPEN from 11:00 through 00:29 (crossing midnight)")
    class Open {

        @Test
        @DisplayName("11:00 is OPEN (inclusive start)")
        void opensAtElevenSharp() {
            assertEquals(ServiceStatus.OPEN, policy.statusAt(11, 0));
        }

        @Test
        @DisplayName("23:59 is OPEN")
        void openJustBeforeMidnight() {
            assertEquals(ServiceStatus.OPEN, policy.statusAt(23, 59));
        }

        @Test
        @DisplayName("00:00 is OPEN")
        void openAtMidnight() {
            assertEquals(ServiceStatus.OPEN, policy.statusAt(0, 0));
        }

        @Test
        @DisplayName("00:29 is OPEN (last open minute)")
        void openAtZeroTwentyNine() {
            assertEquals(ServiceStatus.OPEN, policy.statusAt(0, 29));
        }

        @ParameterizedTest(name = "{0}:{1} is OPEN")
        @CsvSource({
                "11, 1",
                "11, 59",
                "12, 0",
                "12, 30",
                "15, 45",
                "18, 0",
                "20, 30",
                "22, 0",
                "23, 0",
                "23, 30",
                "0, 1",
                "0, 15",
                "0, 28"
        })
        void openThroughoutWindow(int hour, int minute) {
            assertEquals(ServiceStatus.OPEN, policy.statusAt(hour, minute));
        }

        @Test
        @DisplayName("Every minute from 11:00 to 23:59 is OPEN")
        void everyMinuteElevenToMidnightIsOpen() {
            for (int h = 11; h <= 23; h++) {
                for (int m = 0; m <= 59; m++) {
                    assertEquals(ServiceStatus.OPEN, policy.statusAt(h, m),
                            "Expected OPEN at " + h + ":" + m);
                }
            }
        }

        @Test
        @DisplayName("Every minute from 00:00 to 00:29 is OPEN")
        void everyMinuteAfterMidnightUntilLastCallIsOpen() {
            for (int m = 0; m <= 29; m++) {
                assertEquals(ServiceStatus.OPEN, policy.statusAt(0, m),
                        "Expected OPEN at 0:" + m);
            }
        }
    }

    @Nested
    @DisplayName("R2: LAST_CALL from 00:30 through 00:59")
    class LastCall {

        @Test
        @DisplayName("00:30 is LAST_CALL (inclusive start)")
        void lastCallStartsAtZeroThirty() {
            assertEquals(ServiceStatus.LAST_CALL, policy.statusAt(0, 30));
        }

        @Test
        @DisplayName("00:59 is LAST_CALL (inclusive end)")
        void lastCallEndsAtZeroFiftyNine() {
            assertEquals(ServiceStatus.LAST_CALL, policy.statusAt(0, 59));
        }

        @ParameterizedTest(name = "0:{0} is LAST_CALL")
        @CsvSource({"31", "40", "45", "50", "58"})
        void lastCallThroughoutWindow(int minute) {
            assertEquals(ServiceStatus.LAST_CALL, policy.statusAt(0, minute));
        }

        @Test
        @DisplayName("Every minute from 00:30 to 00:59 is LAST_CALL")
        void everyMinuteOfLastCall() {
            for (int m = 30; m <= 59; m++) {
                assertEquals(ServiceStatus.LAST_CALL, policy.statusAt(0, m),
                        "Expected LAST_CALL at 0:" + m);
            }
        }

        @Test
        @DisplayName("LAST_CALL only happens in hour 0, not at minutes 30-59 of other hours")
        void lastCallOnlyInHourZero() {
            assertEquals(ServiceStatus.OPEN, policy.statusAt(23, 30));
            assertEquals(ServiceStatus.OPEN, policy.statusAt(12, 45));
            assertEquals(ServiceStatus.CLOSED, policy.statusAt(1, 30));
            assertEquals(ServiceStatus.CLOSED, policy.statusAt(10, 45));
        }
    }

    @Nested
    @DisplayName("R3: CLOSED from 01:00 through 10:59")
    class Closed {

        @Test
        @DisplayName("01:00 is CLOSED (inclusive start)")
        void closedAtOne() {
            assertEquals(ServiceStatus.CLOSED, policy.statusAt(1, 0));
        }

        @Test
        @DisplayName("10:59 is CLOSED (inclusive end)")
        void closedAtTenFiftyNine() {
            assertEquals(ServiceStatus.CLOSED, policy.statusAt(10, 59));
        }

        @ParameterizedTest(name = "{0}:{1} is CLOSED")
        @CsvSource({
                "1, 1",
                "1, 59",
                "2, 0",
                "3, 30",
                "5, 0",
                "6, 15",
                "8, 0",
                "9, 59",
                "10, 0",
                "10, 30",
                "10, 58"
        })
        void closedThroughoutWindow(int hour, int minute) {
            assertEquals(ServiceStatus.CLOSED, policy.statusAt(hour, minute));
        }

        @Test
        @DisplayName("Every minute from 01:00 to 10:59 is CLOSED")
        void everyMinuteOfClosedWindow() {
            for (int h = 1; h <= 10; h++) {
                for (int m = 0; m <= 59; m++) {
                    assertEquals(ServiceStatus.CLOSED, policy.statusAt(h, m),
                            "Expected CLOSED at " + h + ":" + m);
                }
            }
        }
    }

    @Nested
    @DisplayName("Boundary transitions")
    class Transitions {

        @Test
        @DisplayName("23:59 -> 00:00 stays OPEN across midnight")
        void midnightCrossingStaysOpen() {
            assertEquals(ServiceStatus.OPEN, policy.statusAt(23, 59));
            assertEquals(ServiceStatus.OPEN, policy.statusAt(0, 0));
        }

        @Test
        @DisplayName("00:29 OPEN -> 00:30 LAST_CALL")
        void openToLastCall() {
            assertEquals(ServiceStatus.OPEN, policy.statusAt(0, 29));
            assertEquals(ServiceStatus.LAST_CALL, policy.statusAt(0, 30));
        }

        @Test
        @DisplayName("00:59 LAST_CALL -> 01:00 CLOSED")
        void lastCallToClosed() {
            assertEquals(ServiceStatus.LAST_CALL, policy.statusAt(0, 59));
            assertEquals(ServiceStatus.CLOSED, policy.statusAt(1, 0));
        }

        @Test
        @DisplayName("10:59 CLOSED -> 11:00 OPEN")
        void closedToOpen() {
            assertEquals(ServiceStatus.CLOSED, policy.statusAt(10, 59));
            assertEquals(ServiceStatus.OPEN, policy.statusAt(11, 0));
        }

        @Test
        @DisplayName("Every valid minute of the day maps to exactly the expected status")
        void fullDaySweep() {
            for (int h = 0; h <= 23; h++) {
                for (int m = 0; m <= 59; m++) {
                    ServiceStatus expected;
                    if (h == 0 && m >= 30) {
                        expected = ServiceStatus.LAST_CALL;
                    } else if (h >= 1 && h <= 10) {
                        expected = ServiceStatus.CLOSED;
                    } else {
                        expected = ServiceStatus.OPEN;
                    }
                    ServiceStatus actual = policy.statusAt(h, m);
                    assertNotNull(actual, "Status must not be null at " + h + ":" + m);
                    assertEquals(expected, actual, "Wrong status at " + h + ":" + m);
                }
            }
        }

        @Test
        @DisplayName("Repeated calls give the same result")
        void deterministic() {
            for (int i = 0; i < 3; i++) {
                assertEquals(ServiceStatus.OPEN, policy.statusAt(0, 0));
                assertEquals(ServiceStatus.LAST_CALL, policy.statusAt(0, 45));
                assertEquals(ServiceStatus.CLOSED, policy.statusAt(5, 0));
            }
        }

        @Test
        @DisplayName("Separate instances behave the same way")
        void independentInstances() {
            LastCallPolicy other = new LastCallPolicyImpl();
            assertEquals(policy.statusAt(0, 30), other.statusAt(0, 30));
            assertEquals(policy.statusAt(11, 0), other.statusAt(11, 0));
            assertEquals(policy.statusAt(1, 0), other.statusAt(1, 0));
        }
    }

    @Nested
    @DisplayName("R4: input validation")
    class Validation {

        @ParameterizedTest(name = "hour={0} is rejected")
        @CsvSource({"-1", "24", "25", "-100", "100", "2147483647", "-2147483648"})
        void invalidHourThrows(int hour) {
            assertThrows(IllegalArgumentException.class, () -> policy.statusAt(hour, 0));
        }

        @ParameterizedTest(name = "minute={0} is rejected")
        @CsvSource({"-1", "60", "61", "-100", "100", "2147483647", "-2147483648"})
        void invalidMinuteThrows(int minute) {
            assertThrows(IllegalArgumentException.class, () -> policy.statusAt(12, minute));
        }

        @ParameterizedTest(name = "{0}:{1} is rejected")
        @CsvSource({
                "-1, -1",
                "24, 60",
                "24, 0",
                "0, 60",
                "0, -1",
                "23, 60",
                "-1, 59",
                "24, 59"
        })
        void invalidCombinationsThrow(int hour, int minute) {
            assertThrows(IllegalArgumentException.class, () -> policy.statusAt(hour, minute));
        }

        @Test
        @DisplayName("Invalid minute is rejected even in the LAST_CALL hour")
        void invalidMinuteInHourZero() {
            assertThrows(IllegalArgumentException.class, () -> policy.statusAt(0, 60));
        }

        @Test
        @DisplayName("Invalid minute is rejected even in the CLOSED window")
        void invalidMinuteInClosedWindow() {
            assertThrows(IllegalArgumentException.class, () -> policy.statusAt(5, 75));
        }

        @Test
        @DisplayName("24:00 is not accepted as midnight")
        void twentyFourHundredRejected() {
            assertThrows(IllegalArgumentException.class, () -> policy.statusAt(24, 0));
        }

        @ParameterizedTest(name = "{0}:{1} is accepted")
        @CsvSource({"0, 0", "0, 59", "23, 0", "23, 59", "12, 30"})
        void edgeValidValuesDoNotThrow(int hour, int minute) {
            assertNotNull(policy.statusAt(hour, minute));
        }
    }
}
```

**What the tests cover**
- **R1 (OPEN):** the 11:00 start, 23:59, 00:00 and 00:29, plus checks of every minute in both parts of the window (before and after midnight).
- **R2 (LAST_CALL):** 00:30 and 00:59, every minute in between, and checks that minutes 30–59 of *other* hours do not count as last call.
- **R3 (CLOSED):** 01:00 and 10:59, plus every minute in between.
- **Transitions:** each status change (00:29 to 00:30, 00:59 to 01:00, 10:59 to 11:00) and the midnight crossing, plus a check of all 1,440 valid minutes in a day against the spec.
- **R4 (validation):** hours and minutes just outside the valid range, extreme `int` values, combinations of invalid values, 24:00 being rejected, and the lowest and highest valid values not throwing.
