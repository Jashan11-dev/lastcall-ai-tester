import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class DrinkTaxCalculatorOracleTest {
    private final DrinkTaxCalculator c = new DrinkTaxCalculatorImpl();

    @Test void food() { assertEquals(1050, c.totalCents(1000, false)); }
    @Test void alcohol() { assertEquals(1150, c.totalCents(1000, true)); }
    @Test void alcoholSeparateRounding() { assertEquals(1007, c.totalCents(875, true)); }
    @Test void foodRounding() { assertEquals(919, c.totalCents(875, false)); }
    @Test void halfCentRoundsUp() { assertEquals(11, c.totalCents(10, false)); }
    @Test void zero() { assertEquals(0, c.totalCents(0, true)); }
    @Test void negativeRejected() { assertThrows(IllegalArgumentException.class, () -> c.totalCents(-1, false)); }
}
