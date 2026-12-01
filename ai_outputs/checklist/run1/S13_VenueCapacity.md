Here is a JUnit 5 test class for `VenueCapacityImpl`. I worked out every expected value from the specification alone.

Checklist coverage:
- **Requirements:** R1 to R5 each have tests, and the requirement ID is in the method name.
- **Boundaries:** For the constructor, it uses `maxCapacity` 0 and -1 (invalid), 1 (the smallest valid value) and 2. For `admit()`, it checks the count one below full, exactly full and one more attempt after full. For `leave()`, it checks a count of 1 and a count of 0.
- **Invalid input:** It uses `assertThrows(IllegalArgumentException.class, ...)` for a bad capacity and `assertThrows(IllegalStateException.class, ...)` for `leave()` when nobody is inside.
- **Special values:** It covers a capacity of 1 and `Integer.MAX_VALUE`, plus a count of 0 and a full venue.
- **State and sequences:** It checks the count and remaining places after every step, including after a rejected `admit()` and a rejected `leave()`.
- **Rounding:** The specification has no rounding, so nothing applies here.

```java
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;

import static org.junit.jupiter.api.Assertions.*;

class VenueCapacityTest {

    // ---------------------------------------------------------------
    // R1: constructor validation
    // ---------------------------------------------------------------

    @Test
    @DisplayName("R1: maxCapacity 0 (just outside lower bound) throws IllegalArgumentException")
    void r1_constructorWithZeroCapacityThrows() {
        assertThrows(IllegalArgumentException.class, () -> new VenueCapacityImpl(0));
    }

    @Test
    @DisplayName("R1: negative maxCapacity throws IllegalArgumentException")
    void r1_constructorWithNegativeOneCapacityThrows() {
        assertThrows(IllegalArgumentException.class, () -> new VenueCapacityImpl(-1));
    }

    @ParameterizedTest
    @ValueSource(ints = {-5, -100, Integer.MIN_VALUE})
    @DisplayName("R1: strongly negative maxCapacity throws IllegalArgumentException")
    void r1_constructorWithVeryNegativeCapacityThrows(int max) {
        assertThrows(IllegalArgumentException.class, () -> new VenueCapacityImpl(max));
    }

    @Test
    @DisplayName("R1: maxCapacity 1 (exactly at lower bound) is accepted")
    void r1_constructorWithCapacityOneIsAccepted() {
        assertDoesNotThrow(() -> new VenueCapacityImpl(1));
    }

    @Test
    @DisplayName("R1: maxCapacity 2 (one step inside bound) is accepted")
    void r1_constructorWithCapacityTwoIsAccepted() {
        assertDoesNotThrow(() -> new VenueCapacityImpl(2));
    }

    @Test
    @DisplayName("R1: maxCapacity Integer.MAX_VALUE is accepted")
    void r1_constructorWithMaxIntCapacityIsAccepted() {
        assertDoesNotThrow(() -> new VenueCapacityImpl(Integer.MAX_VALUE));
    }

    // ---------------------------------------------------------------
    // Initial state (spec: new counter starts with 0 guests) + R4
    // ---------------------------------------------------------------

    @Test
    @DisplayName("R4: new counter has currentCount 0")
    void r4_newCounterStartsWithZeroGuests() {
        VenueCapacity v = new VenueCapacityImpl(5);
        assertEquals(0, v.currentCount());
    }

    @Test
    @DisplayName("R4: new counter has remaining equal to maxCapacity")
    void r4_newCounterRemainingEqualsMaxCapacity() {
        VenueCapacity v = new VenueCapacityImpl(5);
        assertEquals(5, v.remaining());
    }

    @Test
    @DisplayName("R4: new counter with capacity 1 has remaining 1")
    void r4_newCounterCapacityOneRemainingIsOne() {
        VenueCapacity v = new VenueCapacityImpl(1);
        assertEquals(1, v.remaining());
    }

    @Test
    @DisplayName("R4: new counter with capacity Integer.MAX_VALUE has remaining Integer.MAX_VALUE")
    void r4_newCounterMaxIntRemaining() {
        VenueCapacity v = new VenueCapacityImpl(Integer.MAX_VALUE);
        assertEquals(0, v.currentCount());
        assertEquals(Integer.MAX_VALUE, v.remaining());
    }

    // ---------------------------------------------------------------
    // R2: admit()
    // ---------------------------------------------------------------

    @Test
    @DisplayName("R2: admit into empty venue returns true")
    void r2_admitIntoEmptyVenueReturnsTrue() {
        VenueCapacity v = new VenueCapacityImpl(3);
        assertTrue(v.admit());
    }

    @Test
    @DisplayName("R2: admit into empty venue increases count to 1")
    void r2_admitIntoEmptyVenueIncrementsCount() {
        VenueCapacity v = new VenueCapacityImpl(3);
        v.admit();
        assertEquals(1, v.currentCount());
        assertEquals(2, v.remaining());
    }

    @Test
    @DisplayName("R2: admit when one below maximum returns true and fills the venue")
    void r2_admitOneBelowMaxReturnsTrueAndFills() {
        VenueCapacity v = new VenueCapacityImpl(3);
        assertTrue(v.admit());
        assertTrue(v.admit());
        assertEquals(2, v.currentCount());
        assertTrue(v.admit()); // count 2 < max 3
        assertEquals(3, v.currentCount());
        assertEquals(0, v.remaining());
    }

    @Test
    @DisplayName("R2: admit when full returns false")
    void r2_admitWhenFullReturnsFalse() {
        VenueCapacity v = new VenueCapacityImpl(2);
        v.admit();
        v.admit();
        assertFalse(v.admit());
    }

    @Test
    @DisplayName("R2: rejected admit leaves count and remaining unchanged")
    void r2_rejectedAdmitLeavesCountUnchanged() {
        VenueCapacity v = new VenueCapacityImpl(2);
        v.admit();
        v.admit();
        v.admit(); // rejected
        assertEquals(2, v.currentCount());
        assertEquals(0, v.remaining());
    }

    @Test
    @DisplayName("R2: repeated admits when full keep returning false and count stays at max")
    void r2_repeatedAdmitsWhenFullStayRejected() {
        VenueCapacity v = new VenueCapacityImpl(2);
        v.admit();
        v.admit();
        for (int i = 0; i < 5; i++) {
            assertFalse(v.admit());
            assertEquals(2, v.currentCount());
            assertEquals(0, v.remaining());
        }
    }

    @Test
    @DisplayName("R2: capacity 1 - first admit true, second admit false")
    void r2_capacityOneAdmitsExactlyOne() {
        VenueCapacity v = new VenueCapacityImpl(1);
        assertTrue(v.admit());
        assertEquals(1, v.currentCount());
        assertEquals(0, v.remaining());
        assertFalse(v.admit());
        assertEquals(1, v.currentCount());
        assertEquals(0, v.remaining());
    }

    @Test
    @DisplayName("R2: admits exactly maxCapacity guests then rejects")
    void r2_admitsExactlyMaxCapacityGuests() {
        int max = 10;
        VenueCapacity v = new VenueCapacityImpl(max);
        for (int i = 1; i <= max; i++) {
            assertTrue(v.admit(), "admit #" + i + " should succeed");
            assertEquals(i, v.currentCount());
            assertEquals(max - i, v.remaining());
        }
        assertFalse(v.admit());
        assertEquals(max, v.currentCount());
        assertEquals(0, v.remaining());
    }

    // ---------------------------------------------------------------
    // R3: leave()
    // ---------------------------------------------------------------

    @Test
    @DisplayName("R3: leave on empty venue throws IllegalStateException")
    void r3_leaveOnEmptyVenueThrows() {
        VenueCapacity v = new VenueCapacityImpl(3);
        assertThrows(IllegalStateException.class, v::leave);
    }

    @Test
    @DisplayName("R3: count stays 0 after rejected leave on empty venue")
    void r3_countStaysZeroAfterRejectedLeave() {
        VenueCapacity v = new VenueCapacityImpl(3);
        assertThrows(IllegalStateException.class, v::leave);
        assertEquals(0, v.currentCount());
        assertEquals(3, v.remaining());
    }

    @Test
    @DisplayName("R3: repeated leaves on empty venue all throw and count stays 0")
    void r3_repeatedLeavesOnEmptyAllThrow() {
        VenueCapacity v = new VenueCapacityImpl(3);
        for (int i = 0; i < 3; i++) {
            assertThrows(IllegalStateException.class, v::leave);
            assertEquals(0, v.currentCount());
            assertEquals(3, v.remaining());
        }
    }

    @Test
    @DisplayName("R3: leave with one guest inside reduces count to 0")
    void r3_leaveWithOneGuestReducesToZero() {
        VenueCapacity v = new VenueCapacityImpl(3);
        v.admit();
        v.leave();
        assertEquals(0, v.currentCount());
        assertEquals(3, v.remaining());
    }

    @Test
    @DisplayName("R3: leave with two guests inside reduces count to 1")
    void r3_leaveWithTwoGuestsReducesToOne() {
        VenueCapacity v = new VenueCapacityImpl(3);
        v.admit();
        v.admit();
        v.leave();
        assertEquals(1, v.currentCount());
        assertEquals(2, v.remaining());
    }

    @Test
    @DisplayName("R3: after last guest leaves, a further leave throws")
    void r3_leaveAfterLastGuestLeftThrows() {
        VenueCapacity v = new VenueCapacityImpl(3);
        v.admit();
        v.leave();
        assertThrows(IllegalStateException.class, v::leave);
        assertEquals(0, v.currentCount());
        assertEquals(3, v.remaining());
    }

    @Test
    @DisplayName("R3: admit still works after a rejected leave")
    void r3_admitWorksAfterRejectedLeave() {
        VenueCapacity v = new VenueCapacityImpl(2);
        assertThrows(IllegalStateException.class, v::leave);
        assertTrue(v.admit());
        assertEquals(1, v.currentCount());
        assertEquals(1, v.remaining());
    }

    // ---------------------------------------------------------------
    // R4: currentCount / remaining relationship
    // ---------------------------------------------------------------

    @Test
    @DisplayName("R4: remaining equals maxCapacity minus currentCount after each step of a sequence")
    void r4_remainingTracksCountThroughSequence() {
        int max = 4;
        VenueCapacity v = new VenueCapacityImpl(max);

        v.admit();
        assertEquals(1, v.currentCount());
        assertEquals(3, v.remaining());

        v.admit();
        assertEquals(2, v.currentCount());
        assertEquals(2, v.remaining());

        v.leave();
        assertEquals(1, v.currentCount());
        assertEquals(3, v.remaining());

        v.admit();
        v.admit();
        v.admit();
        assertEquals(4, v.currentCount());
        assertEquals(0, v.remaining());

        assertFalse(v.admit());
        assertEquals(4, v.currentCount());
        assertEquals(0, v.remaining());
    }

    @Test
    @DisplayName("R4: currentCount and remaining do not change state when queried repeatedly")
    void r4_queriesDoNotChangeState() {
        VenueCapacity v = new VenueCapacityImpl(5);
        v.admit();
        v.admit();
        for (int i = 0; i < 3; i++) {
            assertEquals(2, v.currentCount());
            assertEquals(3, v.remaining());
        }
    }

    @Test
    @DisplayName("R4: remaining is 0 when venue is full")
    void r4_remainingIsZeroWhenFull() {
        VenueCapacity v = new VenueCapacityImpl(3);
        v.admit();
        v.admit();
        v.admit();
        assertEquals(0, v.remaining());
    }

    // ---------------------------------------------------------------
    // R5: re-admission after leaving a full venue
    // ---------------------------------------------------------------

    @Test
    @DisplayName("R5: after a guest leaves a full venue, admit returns true")
    void r5_admitSucceedsAfterLeaveFromFullVenue() {
        VenueCapacity v = new VenueCapacityImpl(2);
        v.admit();
        v.admit();
        assertFalse(v.admit());
        v.leave();
        assertTrue(v.admit());
    }

    @Test
    @DisplayName("R5: count and remaining after leave from full then re-admit")
    void r5_stateAfterLeaveFromFullAndReadmit() {
        VenueCapacity v = new VenueCapacityImpl(2);
        v.admit();
        v.admit();

        v.leave();
        assertEquals(1, v.currentCount());
        assertEquals(1, v.remaining());

        assertTrue(v.admit());
        assertEquals(2, v.currentCount());
        assertEquals(0, v.remaining());
    }

    @Test
    @DisplayName("R5: venue is full again after re-admission, next admit rejected")
    void r5_fullAgainAfterReadmission() {
        VenueCapacity v = new VenueCapacityImpl(2);
        v.admit();
        v.admit();
        v.leave();
        v.admit();
        assertFalse(v.admit());
        assertEquals(2, v.currentCount());
        assertEquals(0, v.remaining());
    }

    @Test
    @DisplayName("R5: capacity 1 - full, leave, re-admit, full again")
    void r5_capacityOneCycle() {
        VenueCapacity v = new VenueCapacityImpl(1);
        assertTrue(v.admit());
        assertFalse(v.admit());
        v.leave();
        assertEquals(0, v.currentCount());
        assertEquals(1, v.remaining());
        assertTrue(v.admit());
        assertEquals(1, v.currentCount());
        assertEquals(0, v.remaining());
        assertFalse(v.admit());
        assertEquals(1, v.currentCount());
    }

    @Test
    @DisplayName("R5: multiple leave/admit cycles at capacity keep working")
    void r5_repeatedCyclesAtCapacity() {
        VenueCapacity v = new VenueCapacityImpl(3);
        v.admit();
        v.admit();
        v.admit();
        for (int i = 0; i < 5; i++) {
            v.leave();
            assertEquals(2, v.currentCount());
            assertEquals(1, v.remaining());
            assertTrue(v.admit());
            assertEquals(3, v.currentCount());
            assertEquals(0, v.remaining());
            assertFalse(v.admit());
            assertEquals(3, v.currentCount());
        }
    }

    // ---------------------------------------------------------------
    // Mixed sequences (state after rejected operations)
    // ---------------------------------------------------------------

    @Test
    @DisplayName("Sequence: fill, empty completely, rejected leave, refill")
    void sequence_fillEmptyRejectRefill() {
        VenueCapacity v = new VenueCapacityImpl(2);
        assertTrue(v.admit());
        assertTrue(v.admit());
        assertFalse(v.admit());
        assertEquals(2, v.currentCount());

        v.leave();
        assertEquals(1, v.currentCount());
        v.leave();
        assertEquals(0, v.currentCount());
        assertEquals(2, v.remaining());

        assertThrows(IllegalStateException.class, v::leave);
        assertEquals(0, v.currentCount());
        assertEquals(2, v.remaining());

        assertTrue(v.admit());
        assertTrue(v.admit());
        assertFalse(v.admit());
        assertEquals(2, v.currentCount());
        assertEquals(0, v.remaining());
    }

    @Test
    @DisplayName("Sequence: separate instances do not share state")
    void sequence_instancesAreIndependent() {
        VenueCapacity a = new VenueCapacityImpl(2);
        VenueCapacity b = new VenueCapacityImpl(2);
        a.admit();
        a.admit();
        assertEquals(2, a.currentCount());
        assertEquals(0, b.currentCount());
        assertEquals(2, b.remaining());
        assertTrue(b.admit());
        assertEquals(1, b.currentCount());
        assertEquals(2, a.currentCount());
    }
}
```
