import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class ParLevelOrderingOracleTest {
    private final ParLevelOrdering o = new ParLevelOrderingImpl();

    @Test void roundsUpToCases() { assertEquals(12, o.bottlesToOrder(5, 12, 6)); }
    @Test void emptyShelf() { assertEquals(12, o.bottlesToOrder(0, 12, 6)); }
    @Test void atPar() { assertEquals(0, o.bottlesToOrder(12, 12, 6)); }
    @Test void abovePar() { assertEquals(0, o.bottlesToOrder(20, 12, 6)); }
    @Test void oneShort() { assertEquals(6, o.bottlesToOrder(11, 12, 6)); }
    @Test void singleBottleCases() { assertEquals(7, o.bottlesToOrder(5, 12, 1)); }
    @Test void negativeOnHand() { assertThrows(IllegalArgumentException.class, () -> o.bottlesToOrder(-1, 12, 6)); }
    @Test void negativePar() { assertThrows(IllegalArgumentException.class, () -> o.bottlesToOrder(0, -1, 6)); }
    @Test void zeroCaseSize() { assertThrows(IllegalArgumentException.class, () -> o.bottlesToOrder(0, 12, 0)); }
}
