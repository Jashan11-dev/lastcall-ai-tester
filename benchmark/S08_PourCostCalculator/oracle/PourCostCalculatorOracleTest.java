import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class PourCostCalculatorOracleTest {
    private final PourCostCalculator c = new PourCostCalculatorImpl();

    @Test void exact() { assertEquals(120, c.costPerPourCents(3000, 750, 30)); }
    @Test void noPrecisionLoss() { assertEquals(210, c.costPerPourCents(3499, 750, 45)); }
    @Test void halfRoundsUp() { assertEquals(3, c.costPerPourCents(5, 2, 1)); }
    @Test void roundsDown() { assertEquals(333, c.costPerPourCents(1000, 3, 1)); }
    @Test void wholeBottle() { assertEquals(3000, c.costPerPourCents(3000, 750, 750)); }
    @Test void zeroPour() { assertThrows(IllegalArgumentException.class, () -> c.costPerPourCents(3000, 750, 0)); }
    @Test void zeroBottle() { assertThrows(IllegalArgumentException.class, () -> c.costPerPourCents(3000, 0, 30)); }
    @Test void zeroCost() { assertThrows(IllegalArgumentException.class, () -> c.costPerPourCents(0, 750, 30)); }
    @Test void pourTooBig() { assertThrows(IllegalArgumentException.class, () -> c.costPerPourCents(3000, 750, 751)); }
}
