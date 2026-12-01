import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class RoulettePayoutOracleTest {
    private final RoulettePayout r = new RoulettePayoutImpl();

    @Test void straightHit() { assertEquals(3500, r.netResultCents(BetType.STRAIGHT, 17, 17, 100)); }
    @Test void straightMiss() { assertEquals(-100, r.netResultCents(BetType.STRAIGHT, 17, 18, 100)); }
    @Test void redWins() { assertEquals(100, r.netResultCents(BetType.RED, 0, 1, 100)); }
    @Test void redLosesOnBlack() { assertEquals(-100, r.netResultCents(BetType.RED, 0, 2, 100)); }
    @Test void twelveIsRed() { assertEquals(100, r.netResultCents(BetType.RED, 0, 12, 100)); }
    @Test void elevenIsBlack() { assertEquals(100, r.netResultCents(BetType.BLACK, 0, 11, 100)); }
    @Test void redLosesOnZero() { assertEquals(-100, r.netResultCents(BetType.RED, 0, 0, 100)); }
    @Test void blackLosesOnZero() { assertEquals(-100, r.netResultCents(BetType.BLACK, 0, 0, 100)); }
    @Test void evenLosesOnZero() { assertEquals(-100, r.netResultCents(BetType.EVEN, 0, 0, 100)); }
    @Test void evenWins() { assertEquals(100, r.netResultCents(BetType.EVEN, 0, 2, 100)); }
    @Test void oddLosesOnZero() { assertEquals(-100, r.netResultCents(BetType.ODD, 0, 0, 100)); }
    @Test void oddWins() { assertEquals(100, r.netResultCents(BetType.ODD, 0, 35, 100)); }
    @Test void invalidWinning() { assertThrows(IllegalArgumentException.class, () -> r.netResultCents(BetType.RED, 0, 37, 100)); }
    @Test void zeroBet() { assertThrows(IllegalArgumentException.class, () -> r.netResultCents(BetType.RED, 0, 1, 0)); }
    @Test void invalidPick() { assertThrows(IllegalArgumentException.class, () -> r.netResultCents(BetType.STRAIGHT, 37, 1, 100)); }
}
