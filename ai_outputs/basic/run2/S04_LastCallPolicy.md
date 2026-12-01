Here is a JUnit 5 test class for `LastCallPolicyImpl`. It checks every requirement boundary (10:59/11:00, 00:29/00:30, 00:59/01:00, 23:59/00:00), uses parameterized tests for each status band, checks invalid hours and minutes, and finishes with an exhaustive sweep of all 1,440 valid minutes against an independent oracle built from the spec.

```java
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Nested;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.Arguments;
import org.junit.jupiter.params.provider.CsvSource;
import org.junit.jupiter.params.provider.MethodSource;
import org.junit.jupiter.params.provider.ValueSource;

import java.util.EnumMap;
import java.util.Map;
import java.util.stream.Stream;

import static org.junit.jupiter.api.Assertions.*;

class LastCallPolicyTest {

    private LastCallPolicy policy;

    @BeforeEach
    void setUp() {
        policy = new LastCallPolicyImpl();
    }

    // ---------------------------------------------------------------
    // R1: OPEN from 11:00 (inclusive) through 00:29, crossing midnight
    // ---------------------------------------------------------------
    @Nested
    @DisplayName("R1 - OPEN window (11:00 through 00:29)")
    class OpenWindow {

        @Test
        @DisplayName("11:00 is the first OPEN minute")
        void elevenOClockIsOpen() {
            assertEquals(ServiceStatus.OPEN, policy.statusAt(11, 0));
        }

        @Test
        @DisplayName("23:59 is OPEN")
        void lastMinuteOfDayIsOpen() {
            assertEquals(ServiceStatus.OPEN, policy.statusAt(23, 59));
        }

        @Test
        @DisplayName("00:00 (midnight) is OPEN")
        void midnightIsOpen() {
            assertEquals(ServiceStatus.OPEN, policy.statusAt(0, 0));
        }

        @Test
        @DisplayName("00:29 is the last OPEN minute")
        void zeroTwentyNineIsOpen() {
            assertEquals(ServiceStatus.OPEN, policy.statusAt(0, 29));
        }

        @ParameterizedTest(name = "{0}:{1} -> OPEN")
        @CsvSource({
                "11, 0", "11, 1", "11, 30", "11, 59",
                "12, 0", "12, 30",
                "13, 15", "14, 45", "15, 0", "16, 59",
                "17, 0", "18, 30", "19, 59", "20, 0",
                "21, 21", "22, 22", "22, 59",
                "23, 0", "23, 30", "23, 58", "23, 59",
                "0, 0", "0, 1", "0, 15", "0, 28", "0, 29"
        })
        void openTimes(int hour, int minute) {
            assertEquals(ServiceStatus.OPEN, policy.statusAt(hour, minute));
        }

        @ParameterizedTest(name = "every hour {0}:00 between 11 and 23 is OPEN")
        @ValueSource(ints = {11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23})
        void everyOpenHourOnTheHour(int hour) {
            assertEquals(ServiceStatus.OPEN, policy.statusAt(hour, 0));
            assertEquals(ServiceStatus.OPEN, policy.statusAt(hour, 59));
        }
    }

    // ---------------------------------------------------------------
    // R2: LAST_CALL from 00:30 through 00:59
    // ---------------------------------------------------------------
    @Nested
    @DisplayName("R2 - LAST_CALL window (00:30 through 00:59)")
    class LastCallWindow {

        @Test
        @DisplayName("00:30 is the first LAST_CALL minute")
        void zeroThirtyIsLastCall() {
            assertEquals(ServiceStatus.LAST_CALL, policy.statusAt(0, 30));
        }

        @Test
        @DisplayName("00:59 is the last LAST_CALL minute")
        void zeroFiftyNineIsLastCall() {
            assertEquals(ServiceStatus.LAST_CALL, policy.statusAt(0, 59));
        }

        @ParameterizedTest(name = "00:{0} -> LAST_CALL")
        @ValueSource(ints = {30, 31, 35, 40, 44, 45, 50, 55, 58, 59})
        void lastCallTimes(int minute) {
            assertEquals(ServiceStatus.LAST_CALL, policy.statusAt(0, minute));
        }

        @ParameterizedTest(name = "{0}:30 is not LAST_CALL (only hour 0 has last call)")
        @ValueSource(ints = {1, 2, 10, 11, 12, 23})
        void halfPastOtherHoursIsNotLastCall(int hour) {
            assertNotEquals(ServiceStatus.LAST_CALL, policy.statusAt(hour, 30));
        }
    }

    // ---------------------------------------------------------------
    // R3: CLOSED from 01:00 through 10:59
    // ---------------------------------------------------------------
    @Nested
    @DisplayName("R3 - CLOSED window (01:00 through 10:59)")
    class ClosedWindow {

        @Test
        @DisplayName("01:00 is the first CLOSED minute")
        void oneOClockIsClosed() {
            assertEquals(ServiceStatus.CLOSED, policy.statusAt(1, 0));
        }

        @Test
        @DisplayName("10:59 is the last CLOSED minute")
        void tenFiftyNineIsClosed() {
            assertEquals(ServiceStatus.CLOSED, policy.statusAt(10, 59));
        }

        @ParameterizedTest(name = "{0}:{1} -> CLOSED")
        @CsvSource({
                "1, 0", "1, 1", "1, 29", "1, 30", "1, 59",
                "2, 0", "3, 15", "4, 30", "5, 45",
                "6, 0", "7, 7", "8, 30", "9, 59",
                "10, 0", "10, 30", "10, 58", "10, 59"
        })
        void closedTimes(int hour, int minute) {
            assertEquals(ServiceStatus.CLOSED, policy.statusAt(hour, minute));
        }

        @ParameterizedTest(name = "every hour {0} between 1 and 10 is CLOSED")
        @ValueSource(ints = {1, 2, 3, 4, 5, 6, 7, 8, 9, 10})
        void everyClosedHour(int hour) {
            assertEquals(ServiceStatus.CLOSED, policy.statusAt(hour, 0));
            assertEquals(ServiceStatus.CLOSED, policy.statusAt(hour, 30));
            assertEquals(ServiceStatus.CLOSED, policy.statusAt(hour, 59));
        }
    }

    // ---------------------------------------------------------------
    // Transition boundaries (each pair is one minute apart)
    // ---------------------------------------------------------------
    @Nested
    @DisplayName("Transitions between statuses")
    class Transitions {

        static Stream<Arguments> transitions() {
            return Stream.of(
                    // CLOSED -> OPEN at 11:00
                    Arguments.of(10, 59, ServiceStatus.CLOSED, 11, 0, ServiceStatus.OPEN),
                    // OPEN -> OPEN across midnight
                    Arguments.of(23, 59, ServiceStatus.OPEN, 0, 0, ServiceStatus.OPEN),
                    // OPEN -> LAST_CALL at 00:30
                    Arguments.of(0, 29, ServiceStatus.OPEN, 0, 30, ServiceStatus.LAST_CALL),
                    // LAST_CALL -> CLOSED at 01:00
                    Arguments.of(0, 59, ServiceStatus.LAST_CALL, 1, 0, ServiceStatus.CLOSED)
            );
        }

        @ParameterizedTest(name = "{0}:{1} {2} -> {3}:{4} {5}")
        @MethodSource("transitions")
        void transitionBoundary(int h1, int m1, ServiceStatus s1,
                                int h2, int m2, ServiceStatus s2) {
            assertEquals(s1, policy.statusAt(h1, m1), "before boundary");
            assertEquals(s2, policy.statusAt(h2, m2), "after boundary");
        }
    }

    // ---------------------------------------------------------------
    // R4: input validation
    // ---------------------------------------------------------------
    @Nested
    @DisplayName("R4 - invalid input throws IllegalArgumentException")
    class Validation {

        @ParameterizedTest(name = "hour {0} is invalid")
        @ValueSource(ints = {-1, -2, -23, -100, 24, 25, 100, Integer.MIN_VALUE, Integer.MAX_VALUE})
        void invalidHourThrows(int hour) {
            assertThrows(IllegalArgumentException.class, () -> policy.statusAt(hour, 0));
        }

        @ParameterizedTest(name = "minute {0} is invalid")
        @ValueSource(ints = {-1, -2, -59, -100, 60, 61, 100, Integer.MIN_VALUE, Integer.MAX_VALUE})
        void invalidMinuteThrows(int minute) {
            assertThrows(IllegalArgumentException.class, () -> policy.statusAt(12, minute));
        }

        @ParameterizedTest(name = "{0}:{1} is invalid")
        @CsvSource({
                "24, 0",     // 24:00 is not a valid 24-hour clock value here
                "24, 59",
                "-1, 59",
                "0, 60",     // would wrap to 01:00 if not validated
                "0, -1",     // would wrap to 23:59 if not validated
                "10, 60",    // would wrap to 11:00 if not validated
                "23, 60",    // would wrap to 00:00 if not validated
                "0, 90",
                "-1, -1",
                "24, 60",
                "25, 30",
                "99, 99"
        })
        void invalidCombinationsThrow(int hour, int minute) {
            assertThrows(IllegalArgumentException.class, () -> policy.statusAt(hour, minute));
        }

        @Test
        @DisplayName("Invalid minute throws even in each status band")
        void invalidMinuteThrowsForEveryValidHour() {
            for (int hour = 0; hour <= 23; hour++) {
                final int h = hour;
                assertThrows(IllegalArgumentException.class, () -> policy.statusAt(h, 60),
                        "hour " + h + ", minute 60");
                assertThrows(IllegalArgumentException.class, () -> policy.statusAt(h, -1),
                        "hour " + h + ", minute -1");
            }
        }

        @Test
        @DisplayName("Invalid hour throws for every valid minute")
        void invalidHourThrowsForEveryValidMinute() {
            for (int minute = 0; minute <= 59; minute++) {
                final int m = minute;
                assertThrows(IllegalArgumentException.class, () -> policy.statusAt(24, m),
                        "hour 24, minute " + m);
                assertThrows(IllegalArgumentException.class, () -> policy.statusAt(-1, m),
                        "hour -1, minute " + m);
            }
        }

        @ParameterizedTest(name = "valid extreme {0}:{1} does not throw")
        @CsvSource({"0, 0", "0, 59", "23, 0", "23, 59"})
        void validExtremesDoNotThrow(int hour, int minute) {
            assertDoesNotThrow(() -> policy.statusAt(hour, minute));
        }
    }

    // ---------------------------------------------------------------
    // Whole-day checks
    // ---------------------------------------------------------------
    @Nested
    @DisplayName("Whole day")
    class WholeDay {

        /** Independent oracle written directly from R1-R3. */
        private ServiceStatus expected(int hour, int minute) {
            int t = hour * 60 + minute;
            if (t >= 60 && t < 11 * 60) {
                return ServiceStatus.CLOSED;     // 01:00 - 10:59
            }
            if (t >= 30 && t < 60) {
                return ServiceStatus.LAST_CALL;  // 00:30 - 00:59
            }
            return ServiceStatus.OPEN;           // 11:00 - 23:59 and 00:00 - 00:29
        }

        @Test
        @DisplayName("Every valid minute of the day matches the spec")
        void everyMinuteMatchesSpec() {
            for (int hour = 0; hour <= 23; hour++) {
                for (int minute = 0; minute <= 59; minute++) {
                    assertEquals(expected(hour, minute), policy.statusAt(hour, minute),
                            String.format("at %02d:%02d", hour, minute));
                }
            }
        }

        @Test
        @DisplayName("Minute counts per status: 810 OPEN, 30 LAST_CALL, 600 CLOSED")
        void statusMinuteCounts() {
            Map<ServiceStatus, Integer> counts = new EnumMap<>(ServiceStatus.class);
            for (ServiceStatus s : ServiceStatus.values()) {
                counts.put(s, 0);
            }
            for (int hour = 0; hour <= 23; hour++) {
                for (int minute = 0; minute <= 59; minute++) {
                    ServiceStatus s = policy.statusAt(hour, minute);
                    assertNotNull(s, String.format("null status at %02d:%02d", hour, minute));
                    counts.merge(s, 1, Integer::sum);
                }
            }
            // OPEN: 11:00-23:59 (780) + 00:00-00:29 (30) = 810
            assertEquals(810, counts.get(ServiceStatus.OPEN));
            assertEquals(30, counts.get(ServiceStatus.LAST_CALL));
            // CLOSED: 01:00-10:59 = 600
            assertEquals(600, counts.get(ServiceStatus.CLOSED));
        }

        @Test
        @DisplayName("Status is deterministic across repeated calls and instances")
        void deterministic() {
            LastCallPolicy other = new LastCallPolicyImpl();
            for (int hour = 0; hour <= 23; hour++) {
                for (int minute = 0; minute <= 59; minute++) {
                    ServiceStatus first = policy.statusAt(hour, minute);
                    assertEquals(first, policy.statusAt(hour, minute));
                    assertEquals(first, other.statusAt(hour, minute));
                }
            }
        }

        @Test
        @DisplayName("A failed (invalid) call does not affect later valid calls")
        void invalidCallDoesNotCorruptState() {
            assertThrows(IllegalArgumentException.class, () -> policy.statusAt(24, 0));
            assertEquals(ServiceStatus.OPEN, policy.statusAt(0, 0));
            assertThrows(IllegalArgumentException.class, () -> policy.statusAt(0, 60));
            assertEquals(ServiceStatus.LAST_CALL, policy.statusAt(0, 30));
            assertEquals(ServiceStatus.CLOSED, policy.statusAt(1, 0));
        }
    }

    @Test
    @DisplayName("Implementation is usable through the LastCallPolicy interface")
    void implementsInterface() {
        Object impl = new LastCallPolicyImpl();
        assertTrue(impl instanceof LastCallPolicy);
    }
}
```

**What it covers:**
- **R1 (OPEN):** both ends of the window (11:00 and 00:29), the wrap past midnight (23:59 and 00:00), and spot checks in every open hour.
- **R2 (LAST_CALL):** 00:30 to 00:59 inclusive, plus a check that minute 30 of any other hour is not last call.
- **R3 (CLOSED):** 01:00 to 10:59 inclusive, checked in every closed hour.
- **Transitions:** each pair of times one minute either side of a status change.
- **R4 (validation):** out-of-range hours and minutes, including `Integer.MIN_VALUE`/`MAX_VALUE`, and values that an implementation might quietly roll over (for example 23:60 becoming 00:00 or 00:-1 becoming 23:59). A valid hour with a bad minute must throw, and so must a bad hour with a valid minute.
- **Whole day:** every one of the 1,440 valid minutes is compared with an oracle written straight from the spec. The test also counts minutes per status (810 / 30 / 600) and checks that results are the same on repeat calls and across instances.
