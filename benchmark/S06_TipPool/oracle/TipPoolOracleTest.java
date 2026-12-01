import java.util.HashMap;
import java.util.Map;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class TipPoolOracleTest {
    private final TipPool p = new TipPoolImpl();

    private static Map<String, Integer> m(Object... kv) {
        Map<String, Integer> map = new HashMap<>();
        for (int i = 0; i < kv.length; i += 2) map.put((String) kv[i], (Integer) kv[i + 1]);
        return map;
    }

    @Test void equalSplit() { assertEquals(m("A", 500, "B", 500), p.distribute(1000, m("A", 60, "B", 60))); }
    @Test void leftoverByLargestRemainder() { assertEquals(m("A", 33, "B", 67), p.distribute(100, m("A", 10, "B", 20))); }
    @Test void tieBrokenAlphabetically() { assertEquals(m("Ali", 34, "Ben", 33, "Cara", 33), p.distribute(100, m("Cara", 1, "Ali", 1, "Ben", 1))); }
    @Test void zeroMinutesIncluded() { assertEquals(m("A", 100, "Z", 0), p.distribute(100, m("A", 30, "Z", 0))); }
    @Test void emptyRejected() { assertThrows(IllegalArgumentException.class, () -> p.distribute(100, new HashMap<>())); }
    @Test void negativeMinutesRejected() { assertThrows(IllegalArgumentException.class, () -> p.distribute(100, m("A", -5))); }
    @Test void allZeroRejected() { assertThrows(IllegalArgumentException.class, () -> p.distribute(100, m("A", 0, "B", 0))); }
    @Test void negativePoolRejected() { assertThrows(IllegalArgumentException.class, () -> p.distribute(-1, m("A", 10))); }
}
