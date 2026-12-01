import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class LastCallPolicyOracleTest {
    private final LastCallPolicy p = new LastCallPolicyImpl();

    @Test void noon() { assertEquals(ServiceStatus.OPEN, p.statusAt(12, 0)); }
    @Test void beforeMidnight() { assertEquals(ServiceStatus.OPEN, p.statusAt(23, 59)); }
    @Test void midnight() { assertEquals(ServiceStatus.OPEN, p.statusAt(0, 0)); }
    @Test void lastOpenMinute() { assertEquals(ServiceStatus.OPEN, p.statusAt(0, 29)); }
    @Test void lastCallStarts() { assertEquals(ServiceStatus.LAST_CALL, p.statusAt(0, 30)); }
    @Test void lastCallEnds() { assertEquals(ServiceStatus.LAST_CALL, p.statusAt(0, 59)); }
    @Test void closedAtOne() { assertEquals(ServiceStatus.CLOSED, p.statusAt(1, 0)); }
    @Test void closedBeforeOpen() { assertEquals(ServiceStatus.CLOSED, p.statusAt(10, 59)); }
    @Test void opensAtEleven() { assertEquals(ServiceStatus.OPEN, p.statusAt(11, 0)); }
    @Test void invalidTime() { assertThrows(IllegalArgumentException.class, () -> p.statusAt(24, 0)); }
}
