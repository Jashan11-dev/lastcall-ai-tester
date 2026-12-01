import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class ShiftPayCalculatorOracleTest {
    private final ShiftPayCalculator c = new ShiftPayCalculatorImpl();

    @Test void eightHours() { assertEquals(16000, c.grossPayCents(2000, 480)); }
    @Test void nineHours() { assertEquals(19000, c.grossPayCents(2000, 540)); }
    @Test void elevenHours() { assertEquals(25000, c.grossPayCents(2000, 660)); }
    @Test void twelveHours() { assertEquals(28000, c.grossPayCents(2000, 720)); }
    @Test void thirteenHours() { assertEquals(32000, c.grossPayCents(2000, 780)); }
    @Test void zeroMinutes() { assertEquals(0, c.grossPayCents(2000, 0)); }
    @Test void halfCentRoundsUp() { assertEquals(1, c.grossPayCents(30, 1)); }
    @Test void zeroRate() { assertThrows(IllegalArgumentException.class, () -> c.grossPayCents(0, 60)); }
    @Test void negativeMinutes() { assertThrows(IllegalArgumentException.class, () -> c.grossPayCents(2000, -1)); }
    @Test void tooManyMinutes() { assertThrows(IllegalArgumentException.class, () -> c.grossPayCents(2000, 1441)); }
}
