import java.util.ArrayList;
import java.util.Arrays;
import java.util.LinkedHashMap;
import java.util.Map;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class ChipColorUpOracleTest {
    private final ChipColorUp c = new ChipColorUpImpl();

    private static Map<Integer, Integer> chips(int h, int q, int f, int o) {
        Map<Integer, Integer> m = new LinkedHashMap<>();
        m.put(100, h); m.put(25, q); m.put(5, f); m.put(1, o);
        return m;
    }

    @Test void mixed() { assertEquals(chips(1, 1, 2, 2), c.colorUp(137)); }
    @Test void zero() { assertEquals(chips(0, 0, 0, 0), c.colorUp(0)); }
    @Test void quarterOnly() { assertEquals(chips(0, 1, 0, 0), c.colorUp(25)); }
    @Test void onesOnly() { assertEquals(chips(0, 0, 0, 4), c.colorUp(4)); }
    @Test void keyOrder() { assertEquals(Arrays.asList(100, 25, 5, 1), new ArrayList<>(c.colorUp(137).keySet())); }
    @Test void negative() { assertThrows(IllegalArgumentException.class, () -> c.colorUp(-1)); }
}
