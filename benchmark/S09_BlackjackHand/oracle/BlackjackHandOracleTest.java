import java.util.Arrays;
import java.util.Collections;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class BlackjackHandOracleTest {
    private final BlackjackHand h = new BlackjackHandImpl();

    @Test void faceAndNumber() { assertEquals(17, h.handValue(Arrays.asList("K", "7"))); }
    @Test void aceAndKing() { assertEquals(21, h.handValue(Arrays.asList("A", "K"))); }
    @Test void twoAces() { assertEquals(12, h.handValue(Arrays.asList("A", "A"))); }
    @Test void twoAcesAndKing() { assertEquals(12, h.handValue(Arrays.asList("A", "A", "K"))); }
    @Test void tenCard() { assertEquals(19, h.handValue(Arrays.asList("10", "9"))); }
    @Test void empty() { assertEquals(0, h.handValue(Collections.emptyList())); }
    @Test void invalidRank() { assertThrows(IllegalArgumentException.class, () -> h.handValue(Arrays.asList("1"))); }
    @Test void nullList() { assertThrows(IllegalArgumentException.class, () -> h.handValue(null)); }
    @Test void blackjack() { assertTrue(h.isBlackjack(Arrays.asList("A", "K"))); }
    @Test void threeCard21NotBlackjack() { assertFalse(h.isBlackjack(Arrays.asList("7", "7", "7"))); }
}
