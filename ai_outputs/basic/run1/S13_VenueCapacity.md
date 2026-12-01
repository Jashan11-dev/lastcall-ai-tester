Here is a JUnit 5 test suite for `VenueCapacityImpl` that covers R1 through R5, including the boundary cases (capacity 1, exactly full, leaving when empty, and re-admitting after someone leaves).

```java
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;

import static org.junit.jupiter.api.Assertions.*;

class VenueCapacityTest {

    // ---------- R1: constructor validation ----------

    @ParameterizedTest
    @ValueSource(ints = {0, -1, -100, Integer.MIN_VALUE})
    @DisplayName("R1: constructor rejects maxCapacity < 1")
    void constructorRejectsInvalidCapacity(int max) {
        assertThrows(IllegalArgumentException.class, () -> new VenueCapacityImpl(max));
    }

    @ParameterizedTest
    @ValueSource(ints = {1, 2, 50, 1000})
    @DisplayName("R1: constructor accepts maxCapacity >= 1 and starts empty")
    void constructorAcceptsValidCapacity(int max) {
        VenueCapacity v = assertDoesNotThrow(() -> new VenueCapacityImpl(max));
        assertEquals(0, v.currentCount());
        assertEquals(max, v.remaining());
    }

    @Test
    @DisplayName("R1: constructor accepts Integer.MAX_VALUE")
    void constructorAcceptsMaxInt() {
        VenueCapacity v = new VenueCapacityImpl(Integer.MAX_VALUE);
        assertEquals(0, v.currentCount());
        assertEquals(Integer.MAX_VALUE, v.remaining());
    }

    // ---------- R2: admit ----------

    @Test
    @DisplayName("R2: admit into empty venue returns true and increments count")
    void admitIntoEmptyVenue() {
        VenueCapacity v = new VenueCapacityImpl(3);
        assertTrue(v.admit());
        assertEquals(1, v.currentCount());
        assertEquals(2, v.remaining());
    }

    @Test
    @DisplayName("R2: admit succeeds up to and including the maximum")
    void admitUpToMax() {
        VenueCapacity v = new VenueCapacityImpl(3);
        assertTrue(v.admit());
        assertTrue(v.admit());
        assertTrue(v.admit());
        assertEquals(3, v.currentCount());
        assertEquals(0, v.remaining());
    }

    @Test
    @DisplayName("R2: admit when full returns false and leaves count unchanged")
    void admitWhenFull() {
        VenueCapacity v = new VenueCapacityImpl(2);
        v.admit();
        v.admit();
        assertFalse(v.admit());
        assertEquals(2, v.currentCount());
        assertEquals(0, v.remaining());
    }

    @Test
    @DisplayName("R2: repeated admits when full keep returning false")
    void repeatedAdmitsWhenFull() {
        VenueCapacity v = new VenueCapacityImpl(2);
        v.admit();
        v.admit();
        for (int i = 0; i < 5; i++) {
            assertFalse(v.admit());
        }
        assertEquals(2, v.currentCount());
        assertEquals(0, v.remaining());
    }

    @Test
    @DisplayName("R2: capacity 1 admits exactly one guest")
    void capacityOne() {
        VenueCapacity v = new VenueCapacityImpl(1);
        assertTrue(v.admit());
        assertFalse(v.admit());
        assertEquals(1, v.currentCount());
        assertEquals(0, v.remaining());
    }

    @ParameterizedTest
    @ValueSource(ints = {1, 2, 5, 10, 100})
    @DisplayName("R2: exactly maxCapacity admits succeed, the next fails")
    void exactlyMaxAdmitsSucceed(int max) {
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

    // ---------- R3: leave ----------

    @Test
    @DisplayName("R3: leave decrements count")
    void leaveDecrements() {
        VenueCapacity v = new VenueCapacityImpl(5);
        v.admit();
        v.admit();
        v.leave();
        assertEquals(1, v.currentCount());
        assertEquals(4, v.remaining());
    }

    @Test
    @DisplayName("R3: leave on a new (empty) venue throws IllegalStateException and count stays 0")
    void leaveWhenEmptyThrows() {
        VenueCapacity v = new VenueCapacityImpl(3);
        assertThrows(IllegalStateException.class, v::leave);
        assertEquals(0, v.currentCount());
        assertEquals(3, v.remaining());
    }

    @Test
    @DisplayName("R3: leave after everyone has left throws and count stays 0")
    void leaveAfterEmptiedThrows() {
        VenueCapacity v = new VenueCapacityImpl(3);
        v.admit();
        v.leave();
        assertEquals(0, v.currentCount());
        assertThrows(IllegalStateException.class, v::leave);
        assertEquals(0, v.currentCount());
        assertEquals(3, v.remaining());
    }

    @Test
    @DisplayName("R3: repeated leave on empty venue never makes count negative")
    void repeatedLeaveWhenEmpty() {
        VenueCapacity v = new VenueCapacityImpl(2);
        for (int i = 0; i < 3; i++) {
            assertThrows(IllegalStateException.class, v::leave);
        }
        assertEquals(0, v.currentCount());
        assertEquals(2, v.remaining());
        // venue still works normally afterwards
        assertTrue(v.admit());
        assertTrue(v.admit());
        assertFalse(v.admit());
        assertEquals(2, v.currentCount());
    }

    @Test
    @DisplayName("R3: all guests can leave, back to empty")
    void allGuestsLeave() {
        VenueCapacity v = new VenueCapacityImpl(3);
        v.admit();
        v.admit();
        v.admit();
        v.leave();
        v.leave();
        v.leave();
        assertEquals(0, v.currentCount());
        assertEquals(3, v.remaining());
    }

    // ---------- R4: currentCount / remaining ----------

    @Test
    @DisplayName("R4: new counter has 0 guests and full remaining")
    void newCounterState() {
        VenueCapacity v = new VenueCapacityImpl(10);
        assertEquals(0, v.currentCount());
        assertEquals(10, v.remaining());
    }

    @Test
    @DisplayName("R4: query methods do not change state")
    void queriesAreSideEffectFree() {
        VenueCapacity v = new VenueCapacityImpl(4);
        v.admit();
        for (int i = 0; i < 3; i++) {
            assertEquals(1, v.currentCount());
            assertEquals(3, v.remaining());
        }
    }

    @Test
    @DisplayName("R4: remaining always equals max - currentCount through mixed operations")
    void remainingInvariant() {
        int max = 4;
        VenueCapacity v = new VenueCapacityImpl(max);
        assertEquals(max - v.currentCount(), v.remaining());
        v.admit();
        assertEquals(max - v.currentCount(), v.remaining());
        v.admit();
        v.admit();
        assertEquals(max - v.currentCount(), v.remaining());
        v.leave();
        assertEquals(max - v.currentCount(), v.remaining());
        v.admit();
        v.admit();
        v.admit(); // rejected
        assertEquals(4, v.currentCount());
        assertEquals(0, v.remaining());
        try {
            v.leave();
            v.leave();
            v.leave();
            v.leave();
            v.leave(); // throws
            fail("Expected IllegalStateException");
        } catch (IllegalStateException expected) {
            // ok
        }
        assertEquals(0, v.currentCount());
        assertEquals(max, v.remaining());
    }

    @Test
    @DisplayName("R4: separate instances do not share state")
    void instancesAreIndependent() {
        VenueCapacity a = new VenueCapacityImpl(2);
        VenueCapacity b = new VenueCapacityImpl(5);
        a.admit();
        a.admit();
        assertEquals(2, a.currentCount());
        assertEquals(0, b.currentCount());
        assertEquals(5, b.remaining());
        assertTrue(b.admit());
        assertFalse(a.admit());
    }

    // ---------- R5: re-admission after leave from full ----------

    @Test
    @DisplayName("R5: after a guest leaves a full venue, a new guest can be admitted")
    void readmitAfterLeaveFromFull() {
        VenueCapacity v = new VenueCapacityImpl(2);
        assertTrue(v.admit());
        assertTrue(v.admit());
        assertFalse(v.admit());
        v.leave();
        assertEquals(1, v.currentCount());
        assertEquals(1, v.remaining());
        assertTrue(v.admit());
        assertEquals(2, v.currentCount());
        assertEquals(0, v.remaining());
        assertFalse(v.admit());
    }

    @Test
    @DisplayName("R5: capacity 1 cycles admit/leave repeatedly")
    void capacityOneCycles() {
        VenueCapacity v = new VenueCapacityImpl(1);
        for (int i = 0; i < 5; i++) {
            assertTrue(v.admit());
            assertFalse(v.admit());
            assertEquals(1, v.currentCount());
            v.leave();
            assertEquals(0, v.currentCount());
            assertEquals(1, v.remaining());
        }
    }

    @Test
    @DisplayName("R5: only one slot opens per leave")
    void oneSlotPerLeave() {
        VenueCapacity v = new VenueCapacityImpl(3);
        v.admit();
        v.admit();
        v.admit();
        v.leave();
        assertTrue(v.admit());
        assertFalse(v.admit());
        assertEquals(3, v.currentCount());
    }
}
```

Notes:
- R1 checks both sides of the boundary (0 rejected, 1 accepted) plus negative values and `Integer.MIN_VALUE`.
- R2/R5 check that a rejected admit really leaves the count alone, and that leaving a full venue opens exactly one slot.
- R3 checks that the exception does not push the count below 0, and that the counter still works normally after failed `leave()` calls.
- R4 checks that `remaining() == max - currentCount()` holds after every kind of operation, and that two instances don't share state (which catches an accidental `static` counter).
