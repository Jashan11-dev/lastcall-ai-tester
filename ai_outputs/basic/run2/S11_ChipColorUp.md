Here is a JUnit 5 test suite for `ChipColorUpImpl` that covers R1–R5. It includes specific examples, boundary values at each chip denomination, ordering and key-set checks, and property-style checks over a range of amounts.

```java
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;
import org.junit.jupiter.params.provider.ValueSource;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.Map;

import static org.junit.jupiter.api.Assertions.*;

class ChipColorUpTest {

    private static final List<Integer> EXPECTED_KEY_ORDER = Arrays.asList(100, 25, 5, 1);

    private ChipColorUp colorUp;

    @BeforeEach
    void setUp() {
        colorUp = new ChipColorUpImpl();
    }

    // ---------- helpers ----------

    private void assertChips(Map<Integer, Integer> result, int hundreds, int quarters, int fives, int ones) {
        assertNotNull(result, "result map must not be null");
        assertEquals(4, result.size(), "map must contain exactly four keys");
        assertEquals(Integer.valueOf(hundreds), result.get(100), "count of $100 chips");
        assertEquals(Integer.valueOf(quarters), result.get(25), "count of $25 chips");
        assertEquals(Integer.valueOf(fives), result.get(5), "count of $5 chips");
        assertEquals(Integer.valueOf(ones), result.get(1), "count of $1 chips");
    }

    private List<Integer> keysInIterationOrder(Map<Integer, Integer> result) {
        return new ArrayList<>(result.keySet());
    }

    // ---------- R1: greedy / fewest chips ----------

    @Test
    @DisplayName("R1: spec example 137 -> {100:1, 25:1, 5:2, 1:2}")
    void specExample137() {
        assertChips(colorUp.colorUp(137), 1, 1, 2, 2);
    }

    @ParameterizedTest(name = "R1: {0} -> 100x{1}, 25x{2}, 5x{3}, 1x{4}")
    @CsvSource({
            "1,    0, 0, 0, 1",
            "4,    0, 0, 0, 4",
            "5,    0, 0, 1, 0",
            "6,    0, 0, 1, 1",
            "9,    0, 0, 1, 4",
            "10,   0, 0, 2, 0",
            "24,   0, 0, 4, 4",
            "25,   0, 1, 0, 0",
            "26,   0, 1, 0, 1",
            "30,   0, 1, 1, 0",
            "49,   0, 1, 4, 4",
            "50,   0, 2, 0, 0",
            "75,   0, 3, 0, 0",
            "99,   0, 3, 4, 4",
            "100,  1, 0, 0, 0",
            "101,  1, 0, 0, 1",
            "105,  1, 0, 1, 0",
            "125,  1, 1, 0, 0",
            "141,  1, 1, 3, 1",
            "199,  1, 3, 4, 4",
            "200,  2, 0, 0, 0",
            "250,  2, 2, 0, 0",
            "999,  9, 3, 4, 4",
            "1000, 10, 0, 0, 0",
            "1234, 12, 1, 1, 4"
    })
    void greedyBreakdown(int amount, int hundreds, int quarters, int fives, int ones) {
        assertChips(colorUp.colorUp(amount), hundreds, quarters, fives, ones);
    }

    @Test
    @DisplayName("R1: Integer.MAX_VALUE is broken down correctly without overflow")
    void maxIntAmount() {
        // 2147483647 = 21474836 * 100 + 47 ; 47 = 25 + 4*5 + 2
        assertChips(colorUp.colorUp(Integer.MAX_VALUE), 21474836, 1, 4, 2);
    }

    @Test
    @DisplayName("R1: for every amount 0..1000 the chips sum to the amount and use the greedy (minimal) counts")
    void sumAndMinimalityProperty() {
        for (int amount = 0; amount <= 1000; amount++) {
            Map<Integer, Integer> result = colorUp.colorUp(amount);
            int h = result.get(100);
            int q = result.get(25);
            int f = result.get(5);
            int o = result.get(1);

            assertEquals(amount, h * 100 + q * 25 + f * 5 + o, "chips must sum to amount " + amount);

            assertTrue(h >= 0 && q >= 0 && f >= 0 && o >= 0, "counts must be non-negative for " + amount);
            assertTrue(q <= 3, "at most three $25 chips (else use a $100) for " + amount);
            assertTrue(f <= 4, "at most four $5 chips (else use a $25) for " + amount);
            assertTrue(o <= 4, "at most four $1 chips (else use a $5) for " + amount);

            assertEquals(amount / 100, h, "$100 count for " + amount);
            assertEquals((amount % 100) / 25, q, "$25 count for " + amount);
            assertEquals((amount % 25) / 5, f, "$5 count for " + amount);
            assertEquals(amount % 5, o, "$1 count for " + amount);
        }
    }

    // ---------- R2: exactly four keys, including zero counts ----------

    @ParameterizedTest(name = "R2: amount {0} yields exactly keys 100, 25, 5, 1")
    @ValueSource(ints = {0, 1, 5, 25, 100, 137, 200, 26, 104})
    void alwaysContainsExactlyFourKeys(int amount) {
        Map<Integer, Integer> result = colorUp.colorUp(amount);
        assertNotNull(result);
        assertEquals(4, result.size());
        assertTrue(result.containsKey(100));
        assertTrue(result.containsKey(25));
        assertTrue(result.containsKey(5));
        assertTrue(result.containsKey(1));
        for (Integer value : result.values()) {
            assertNotNull(value, "counts must not be null");
        }
    }

    @Test
    @DisplayName("R2: zero-count keys are present with value 0 (e.g. 100 -> 25,5,1 are 0)")
    void zeroCountKeysPresent() {
        Map<Integer, Integer> result = colorUp.colorUp(100);
        assertEquals(Integer.valueOf(0), result.get(25));
        assertEquals(Integer.valueOf(0), result.get(5));
        assertEquals(Integer.valueOf(0), result.get(1));

        Map<Integer, Integer> ones = colorUp.colorUp(3);
        assertEquals(Integer.valueOf(0), ones.get(100));
        assertEquals(Integer.valueOf(0), ones.get(25));
        assertEquals(Integer.valueOf(0), ones.get(5));
        assertEquals(Integer.valueOf(3), ones.get(1));
    }

    // ---------- R3: descending iteration order ----------

    @ParameterizedTest(name = "R3: amount {0} iterates keys as 100, 25, 5, 1")
    @ValueSource(ints = {0, 1, 4, 5, 25, 99, 100, 137, 1000, 1234})
    void iterationOrderIsDescending(int amount) {
        Map<Integer, Integer> result = colorUp.colorUp(amount);
        assertEquals(EXPECTED_KEY_ORDER, keysInIterationOrder(result));
    }

    @Test
    @DisplayName("R3: entrySet iteration order is also 100, 25, 5, 1")
    void entrySetOrderIsDescending() {
        Map<Integer, Integer> result = colorUp.colorUp(137);
        List<Integer> keys = new ArrayList<>();
        List<Integer> values = new ArrayList<>();
        for (Map.Entry<Integer, Integer> e : result.entrySet()) {
            keys.add(e.getKey());
            values.add(e.getValue());
        }
        assertEquals(EXPECTED_KEY_ORDER, keys);
        assertEquals(Arrays.asList(1, 1, 2, 2), values);
    }

    // ---------- R4: zero amount ----------

    @Test
    @DisplayName("R4: 0 returns all four keys with count 0, in descending order")
    void zeroAmount() {
        Map<Integer, Integer> result = colorUp.colorUp(0);
        assertChips(result, 0, 0, 0, 0);
        assertEquals(EXPECTED_KEY_ORDER, keysInIterationOrder(result));
    }

    // ---------- R5: negative amounts ----------

    @ParameterizedTest(name = "R5: negative amount {0} throws IllegalArgumentException")
    @ValueSource(ints = {-1, -5, -25, -100, -137, Integer.MIN_VALUE})
    void negativeAmountThrows(int amount) {
        assertThrows(IllegalArgumentException.class, () -> colorUp.colorUp(amount));
    }

    // ---------- general robustness ----------

    @Test
    @DisplayName("Repeated calls on the same instance are independent")
    void repeatedCallsIndependent() {
        Map<Integer, Integer> first = colorUp.colorUp(137);
        Map<Integer, Integer> second = colorUp.colorUp(6);
        assertChips(second, 0, 0, 1, 1);
        Map<Integer, Integer> third = colorUp.colorUp(137);
        assertChips(third, 1, 1, 2, 2);
        assertEquals(first, third);
    }

    @Test
    @DisplayName("A failed negative call does not affect subsequent valid calls")
    void negativeCallDoesNotCorruptState() {
        assertThrows(IllegalArgumentException.class, () -> colorUp.colorUp(-10));
        assertChips(colorUp.colorUp(30), 0, 1, 1, 0);
    }

    @Test
    @DisplayName("Implements the ChipColorUp interface")
    void implementsInterface() {
        assertTrue(new ChipColorUpImpl() instanceof ChipColorUp);
    }
}
```

**What's covered:**
- **R1**: the spec example (137), boundaries at and around every chip value (4/5, 24/25, 99/100, 199/200), large values including `Integer.MAX_VALUE`, and a loop over 0–1000 that checks the chips add up to the amount and match the greedy counts.
- **R2**: checks that the map has exactly four keys, with no null counts and zero-count keys still present.
- **R3**: checks the key order through both `keySet()` and `entrySet()`.
- **R4**: checks that 0 gives all-zero counts with the keys in the right order.
- **R5**: checks that several negative inputs, including `Integer.MIN_VALUE`, throw `IllegalArgumentException`.
- **Robustness**: checks that repeated calls don't affect each other, including after a call that threw an exception.
