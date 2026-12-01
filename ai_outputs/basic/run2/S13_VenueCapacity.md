Here is a JUnit 5 test suite for `VenueCapacityImpl`. It covers each requirement (R1–R5), plus boundary cases (capacity 1, the exact full point, emptying the venue) and checks that a rejected operation leaves the state unchanged.

```java
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Nested;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;

import static org.junit.jupiter.api.Assertions.*;

class VenueCapacityTest {

    // ---------------------------------------------------------------
    // R1 - constructor validation
    // ---------------------------------------------------------------
    @Nested
    @DisplayName("R1: constructor")
    class ConstructorTests {

        @ParameterizedTest
        @ValueSource(ints = {0, -1, -5, Integer.MIN_VALUE})
        @DisplayName("throws IllegalArgumentException when maxCapacity < 1")
        void rejectsInvalidCapacity(int max) {
            assertThrows(IllegalArgumentException.class, () -> new VenueCapacityImpl(max));
        }

        @ParameterizedTest
        @ValueSource(ints = {1, 2, 10, 500})
        @DisplayName("accepts maxCapacity >= 1 and starts empty")
        void acceptsValidCapacity(int max) {
            VenueCapacityImpl venue = assertDoesNotThrow(() -> new VenueCapacityImpl(max));
            assertEquals(0, venue.currentCount());
            assertEquals(max, venue.remaining());
        }

        @Test
        @DisplayName("accepts the minimum valid capacity of 1")
        void acceptsCapacityOne() {
            VenueCapacityImpl venue = new VenueCapacityImpl(1);
            assertEquals(0, venue.currentCount());
            assertEquals(1, venue.remaining());
        }

        @Test
        @DisplayName("accepts Integer.MAX_VALUE as capacity")
        void acceptsMaxInt() {
            VenueCapacityImpl venue = new VenueCapacityImpl(Integer.MAX_VALUE);
            assertEquals(0, venue.currentCount());
            assertEquals(Integer.MAX_VALUE, venue.remaining());
        }

        @Test
        @DisplayName("implementation is a VenueCapacity")
        void implementsInterface() {
            VenueCapacity venue = new VenueCapacityImpl(3);
            assertNotNull(venue);
        }
    }

    // ---------------------------------------------------------------
    // R2 - admit()
    // ---------------------------------------------------------------
    @Nested
    @DisplayName("R2: admit()")
    class AdmitTests {

        @Test
        @DisplayName("admits a guest into an empty venue")
        void admitIntoEmpty() {
            VenueCapacityImpl venue = new VenueCapacityImpl(3);
            assertTrue(venue.admit());
            assertEquals(1, venue.currentCount());
            assertEquals(2, venue.remaining());
        }

        @Test
        @DisplayName("admits guests up to exactly the maximum")
        void admitUpToMax() {
            VenueCapacityImpl venue = new VenueCapacityImpl(5);
            for (int i = 1; i <= 5; i++) {
                assertTrue(venue.admit(), "admit #" + i + " should succeed");
                assertEquals(i, venue.currentCount());
                assertEquals(5 - i, venue.remaining());
            }
        }

        @Test
        @DisplayName("returns false when full and leaves count unchanged")
        void admitWhenFull() {
            VenueCapacityImpl venue = new VenueCapacityImpl(2);
            assertTrue(venue.admit());
            assertTrue(venue.admit());

            assertFalse(venue.admit());
            assertEquals(2, venue.currentCount());
            assertEquals(0, venue.remaining());
        }

        @Test
        @DisplayName("repeated admits on a full venue keep returning false")
        void repeatedAdmitWhenFull() {
            VenueCapacityImpl venue = new VenueCapacityImpl(3);
            for (int i = 0; i < 3; i++) {
                assertTrue(venue.admit());
            }
            for (int i = 0; i < 10; i++) {
                assertFalse(venue.admit());
                assertEquals(3, venue.currentCount());
                assertEquals(0, venue.remaining());
            }
        }

        @Test
        @DisplayName("capacity 1: first admit succeeds, second fails")
        void capacityOne() {
            VenueCapacityImpl venue = new VenueCapacityImpl(1);
            assertTrue(venue.admit());
            assertEquals(1, venue.currentCount());
            assertEquals(0, venue.remaining());

            assertFalse(venue.admit());
            assertEquals(1, venue.currentCount());
            assertEquals(0, venue.remaining());
        }

        @ParameterizedTest
        @ValueSource(ints = {1, 2, 7, 50})
        @DisplayName("exactly maxCapacity admits succeed, the next one fails")
        void exactlyMaxAdmits(int max) {
            VenueCapacityImpl venue = new VenueCapacityImpl(max);
            int successes = 0;
            for (int i = 0; i < max + 5; i++) {
                if (venue.admit()) {
                    successes++;
                }
            }
            assertEquals(max, successes);
            assertEquals(max, venue.currentCount());
            assertEquals(0, venue.remaining());
        }
    }

    // ---------------------------------------------------------------
    // R3 - leave()
    // ---------------------------------------------------------------
    @Nested
    @DisplayName("R3: leave()")
    class LeaveTests {

        @Test
        @DisplayName("removes one guest")
        void leaveRemovesOne() {
            VenueCapacityImpl venue = new VenueCapacityImpl(5);
            venue.admit();
            venue.admit();
            venue.admit();

            venue.leave();
            assertEquals(2, venue.currentCount());
            assertEquals(3, venue.remaining());
        }

        @Test
        @DisplayName("can empty the venue back to 0")
        void leaveUntilEmpty() {
            VenueCapacityImpl venue = new VenueCapacityImpl(4);
            for (int i = 0; i < 3; i++) {
                venue.admit();
            }
            for (int i = 2; i >= 0; i--) {
                venue.leave();
                assertEquals(i, venue.currentCount());
                assertEquals(4 - i, venue.remaining());
            }
        }

        @Test
        @DisplayName("throws IllegalStateException on a new empty venue and count stays 0")
        void leaveWhenNewEmpty() {
            VenueCapacityImpl venue = new VenueCapacityImpl(3);
            assertThrows(IllegalStateException.class, venue::leave);
            assertEquals(0, venue.currentCount());
            assertEquals(3, venue.remaining());
        }

        @Test
        @DisplayName("throws IllegalStateException after venue has been emptied")
        void leaveAfterEmptied() {
            VenueCapacityImpl venue = new VenueCapacityImpl(3);
            venue.admit();
            venue.leave();

            assertThrows(IllegalStateException.class, venue::leave);
            assertEquals(0, venue.currentCount());
            assertEquals(3, venue.remaining());
        }

        @Test
        @DisplayName("repeated leave on empty venue never makes count negative")
        void repeatedLeaveOnEmpty() {
            VenueCapacityImpl venue = new VenueCapacityImpl(2);
            for (int i = 0; i < 5; i++) {
                assertThrows(IllegalStateException.class, venue::leave);
                assertEquals(0, venue.currentCount());
                assertEquals(2, venue.remaining());
            }
        }

        @Test
        @DisplayName("failed leave does not break subsequent admits")
        void admitAfterFailedLeave() {
            VenueCapacityImpl venue = new VenueCapacityImpl(2);
            assertThrows(IllegalStateException.class, venue::leave);

            assertTrue(venue.admit());
            assertTrue(venue.admit());
            assertFalse(venue.admit());
            assertEquals(2, venue.currentCount());
            assertEquals(0, venue.remaining());
        }

        @Test
        @DisplayName("capacity 1: admit then leave returns to empty")
        void capacityOneLeave() {
            VenueCapacityImpl venue = new VenueCapacityImpl(1);
            venue.admit();
            venue.leave();
            assertEquals(0, venue.currentCount());
            assertEquals(1, venue.remaining());
            assertThrows(IllegalStateException.class, venue::leave);
            assertEquals(0, venue.currentCount());
        }
    }

    // ---------------------------------------------------------------
    // R4 - currentCount() / remaining()
    // ---------------------------------------------------------------
    @Nested
    @DisplayName("R4: currentCount() and remaining()")
    class QueryTests {

        @Test
        @DisplayName("new venue: count 0, remaining = max")
        void initialState() {
            VenueCapacityImpl venue = new VenueCapacityImpl(10);
            assertEquals(0, venue.currentCount());
            assertEquals(10, venue.remaining());
        }

        @Test
        @DisplayName("query methods do not change state")
        void queriesArePure() {
            VenueCapacityImpl venue = new VenueCapacityImpl(4);
            venue.admit();
            for (int i = 0; i < 5; i++) {
                assertEquals(1, venue.currentCount());
                assertEquals(3, venue.remaining());
            }
        }

        @Test
        @DisplayName("remaining always equals max - currentCount over a mixed sequence")
        void invariantHoldsOverSequence() {
            int max = 3;
            VenueCapacityImpl venue = new VenueCapacityImpl(max);
            // a = admit, l = leave
            String ops = "aallaaaalalaaalll";
            for (char op : ops.toCharArray()) {
                if (op == 'a') {
                    venue.admit();
                } else {
                    try {
                        venue.leave();
                    } catch (IllegalStateException ignored) {
                        // allowed when empty
                    }
                }
                assertTrue(venue.currentCount() >= 0, "count must never be negative");
                assertTrue(venue.currentCount() <= max, "count must never exceed max");
                assertEquals(max - venue.currentCount(), venue.remaining());
            }
        }

        @Test
        @DisplayName("tracks count correctly through a known sequence")
        void knownSequence() {
            VenueCapacityImpl venue = new VenueCapacityImpl(3);
            assertTrue(venue.admit());   // 1
            assertTrue(venue.admit());   // 2
            venue.leave();               // 1
            assertTrue(venue.admit());   // 2
            assertTrue(venue.admit());   // 3
            assertFalse(venue.admit());  // still 3
            venue.leave();               // 2
            venue.leave();               // 1
            assertEquals(1, venue.currentCount());
            assertEquals(2, venue.remaining());
        }
    }

    // ---------------------------------------------------------------
    // R5 - re-admission after leaving a full venue
    // ---------------------------------------------------------------
    @Nested
    @DisplayName("R5: re-admission after leaving a full venue")
    class ReadmissionTests {

        @Test
        @DisplayName("after a guest leaves a full venue, one new guest can be admitted")
        void admitAfterLeaveFromFull() {
            VenueCapacityImpl venue = new VenueCapacityImpl(3);
            for (int i = 0; i < 3; i++) {
                assertTrue(venue.admit());
            }
            assertFalse(venue.admit());

            venue.leave();
            assertEquals(2, venue.currentCount());
            assertEquals(1, venue.remaining());

            assertTrue(venue.admit());
            assertEquals(3, venue.currentCount());
            assertEquals(0, venue.remaining());

            assertFalse(venue.admit());
            assertEquals(3, venue.currentCount());
        }

        @Test
        @DisplayName("capacity 1: leave then admit works repeatedly")
        void capacityOneCycle() {
            VenueCapacityImpl venue = new VenueCapacityImpl(1);
            for (int cycle = 0; cycle < 5; cycle++) {
                assertTrue(venue.admit());
                assertFalse(venue.admit());
                assertEquals(1, venue.currentCount());
                venue.leave();
                assertEquals(0, venue.currentCount());
                assertEquals(1, venue.remaining());
            }
        }

        @Test
        @DisplayName("two guests leave a full venue, exactly two can be re-admitted")
        void twoLeaveTwoAdmit() {
            VenueCapacityImpl venue = new VenueCapacityImpl(4);
            for (int i = 0; i < 4; i++) {
                venue.admit();
            }
            venue.leave();
            venue.leave();

            assertTrue(venue.admit());
            assertTrue(venue.admit());
            assertFalse(venue.admit());
            assertEquals(4, venue.currentCount());
            assertEquals(0, venue.remaining());
        }
    }

    // ---------------------------------------------------------------
    // Independence of instances
    // ---------------------------------------------------------------
    @Test
    @DisplayName("separate instances do not share state")
    void instancesAreIndependent() {
        VenueCapacityImpl a = new VenueCapacityImpl(2);
        VenueCapacityImpl b = new VenueCapacityImpl(5);

        a.admit();
        a.admit();

        assertEquals(2, a.currentCount());
        assertEquals(0, a.remaining());
        assertEquals(0, b.currentCount());
        assertEquals(5, b.remaining());

        assertThrows(IllegalStateException.class, b::leave);
        assertEquals(2, a.currentCount());
    }
}
```
