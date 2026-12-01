import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class BlackjackPayoutOracleTest {
    private final BlackjackPayout p = new BlackjackPayoutImpl();

    @Test void blackjack() { assertEquals(1500, p.netResultCents(1000, Outcome.BLACKJACK)); }
    @Test void blackjackRoundsDown() { assertEquals(37, p.netResultCents(25, Outcome.BLACKJACK)); }
    @Test void win() { assertEquals(1000, p.netResultCents(1000, Outcome.WIN)); }
    @Test void push() { assertEquals(0, p.netResultCents(1000, Outcome.PUSH)); }
    @Test void lose() { assertEquals(-1000, p.netResultCents(1000, Outcome.LOSE)); }
    @Test void surrenderEven() { assertEquals(-500, p.netResultCents(1000, Outcome.SURRENDER)); }
    @Test void surrenderOddRoundsAgainstPlayer() { assertEquals(-13, p.netResultCents(25, Outcome.SURRENDER)); }
    @Test void zeroBet() { assertThrows(IllegalArgumentException.class, () -> p.netResultCents(0, Outcome.WIN)); }
    @Test void nullOutcome() { assertThrows(IllegalArgumentException.class, () -> p.netResultCents(100, null)); }
}
