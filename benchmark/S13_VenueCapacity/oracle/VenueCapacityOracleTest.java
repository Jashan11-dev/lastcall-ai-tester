import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class VenueCapacityOracleTest {
    @Test void admitsUpToCapacity() {
        VenueCapacity v = new VenueCapacityImpl(2);
        assertTrue(v.admit());
        assertTrue(v.admit());
        assertFalse(v.admit());
        assertEquals(2, v.currentCount());
        assertEquals(0, v.remaining());
    }
    @Test void leaveThenAdmit() {
        VenueCapacity v = new VenueCapacityImpl(1);
        assertTrue(v.admit());
        v.leave();
        assertEquals(0, v.currentCount());
        assertTrue(v.admit());
    }
    @Test void leaveWhenEmpty() {
        VenueCapacity v = new VenueCapacityImpl(5);
        assertThrows(IllegalStateException.class, v::leave);
        assertEquals(0, v.currentCount());
    }
    @Test void zeroCapacityRejected() { assertThrows(IllegalArgumentException.class, () -> new VenueCapacityImpl(0)); }
    @Test void startsEmpty() { assertEquals(3, new VenueCapacityImpl(3).remaining()); }
}
