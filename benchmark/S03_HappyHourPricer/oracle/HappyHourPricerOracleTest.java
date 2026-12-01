import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class HappyHourPricerOracleTest {
    private final HappyHourPricer p = new HappyHourPricerImpl();

    @Test void duringHappyHour() { assertEquals(750, p.priceCents(1000, 16, 0)); }
    @Test void justBefore() { assertEquals(1000, p.priceCents(1000, 14, 59)); }
    @Test void startInclusive() { assertEquals(750, p.priceCents(1000, 15, 0)); }
    @Test void lastMinute() { assertEquals(750, p.priceCents(1000, 17, 59)); }
    @Test void endExclusive() { assertEquals(1000, p.priceCents(1000, 18, 0)); }
    @Test void discountRoundsDown() { assertEquals(750, p.priceCents(999, 16, 0)); }
    @Test void invalidHour() { assertThrows(IllegalArgumentException.class, () -> p.priceCents(1000, 24, 0)); }
    @Test void invalidMinute() { assertThrows(IllegalArgumentException.class, () -> p.priceCents(1000, 12, 60)); }
    @Test void negativePrice() { assertThrows(IllegalArgumentException.class, () -> p.priceCents(-1, 12, 0)); }
}
