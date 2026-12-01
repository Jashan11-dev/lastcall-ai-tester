import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class TipCalculatorOracleTest {
    private final TipCalculator t = new TipCalculatorImpl();

    @Test void simpleTip() { assertEquals(150, t.tipCents(1000, 15)); }
    @Test void roundsDown() { assertEquals(222, t.tipCents(1234, 18)); }
    @Test void halfRoundsUp() { assertEquals(38, t.tipCents(250, 15)); }
    @Test void zeroPercent() { assertEquals(0, t.tipCents(500, 0)); }
    @Test void hundredPercent() { assertEquals(999, t.tipCents(999, 100)); }
    @Test void largeBill() { assertEquals(2000000, t.tipCents(10000000, 20)); }
    @Test void percentAbove100Rejected() { assertThrows(IllegalArgumentException.class, () -> t.tipCents(100, 101)); }
    @Test void negativePercentRejected() { assertThrows(IllegalArgumentException.class, () -> t.tipCents(100, -1)); }
    @Test void negativeBillRejected() { assertThrows(IllegalArgumentException.class, () -> t.tipCents(-1, 10)); }
}
