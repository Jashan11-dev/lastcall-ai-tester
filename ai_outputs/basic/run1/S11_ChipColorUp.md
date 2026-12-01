Here is a JUnit 5 test class for `ChipColorUpImpl`. It covers each requirement (R1–R5) and adds some invariant checks:

- The chip values add up to the original amount.
- The breakdown is greedy: at most three $25 chips, four $5 chips and four $1 chips, and no counts are negative.
- Repeated calls give the same result.

```java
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

    private static final List<Integer> EXPECTED_ORDER = Arrays.asList(100, 25, 5, 1);

    private Map<Integer, Integer> colorUp(int amount) {
        ChipColorUp sut = new ChipColorUpImpl();
        return sut.colorUp(amount);
    }

    private void assertBreakdown(Map<Integer, Integer> result, int c100, int c25, int c5, int c1) {
        assertNotNull(result, "result must not be null");
        assertEquals(4, result.size(), "map must contain exactly four keys");
        assertEquals(Integer.valueOf(c100), result.get(100), "count of $100 chips");
        assertEquals(Integer.valueOf(c25), result.get(25), "count of $25 chips");
        assertEquals(Integer.valueOf(c5), result.get(5), "count of $5 chips");
        assertEquals(Integer.valueOf(c1), result.get(1), "count of $1 chips");
    }

    private long totalValue(Map<Integer, Integer> result) {
        long sum = 0;
        for (Map.Entry<Integer, Integer> e : result.entrySet()) {
            sum += (long) e.getKey() * e.getValue();
        }
        return sum;
    }

    // ---------------- R1: fewest chips, greedy ----------------

    @Test
    @DisplayName("R1: spec example 137 -> {100:1, 25:1, 5:2, 1:2}")
    void specExample137() {
        assertBreakdown(colorUp(137), 1, 1, 2, 2);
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
            "50,   0, 2, 0, 0",
            "75,   0, 3, 0, 0",
            "99,   0, 3, 4, 4",
            "100,  1, 0, 0, 0",
            "101,  1, 0, 0, 1",
            "105,  1, 0, 1, 0",
            "125,  1, 1, 0, 0",
            "199,  1, 3, 4, 4",
            "200,  2, 0, 0, 0",
            "250,  2, 2, 0, 0",
            "1000, 10, 0, 0, 0",
            "1234, 12, 1, 1, 4",
            "1000000, 10000, 0, 0, 0"
    })
    void greedyBreakdown(int amount, int c100, int c25, int c5, int c1) {
        assertBreakdown(colorUp(amount), c100, c25, c5, c1);
    }

    @Test
    @DisplayName("R1: Integer.MAX_VALUE is broken down correctly")
    void maxIntAmount() {
        // 2147483647 = 21474836*100 + 47 ; 47 = 1*25 + 4*5 + 2*1
        assertBreakdown(colorUp(Integer.MAX_VALUE), 21474836, 1, 4, 2);
    }

    @ParameterizedTest(name = "R1 invariants hold for {0}")
    @ValueSource(ints = {0, 1, 3, 7, 13, 24, 25, 49, 74, 99, 100, 137, 349, 999, 4321, 99999})
    void sumAndGreedyInvariants(int amount) {
        Map<Integer, Integer> r = colorUp(amount);
        assertEquals(amount, totalValue(r), "chip values must add up to the amount");
        for (Integer count : r.values()) {
            assertNotNull(count);
            assertTrue(count >= 0, "counts must be non-negative");
        }
        assertTrue(r.get(25) <= 3, "more than three $25 chips is not minimal");
        assertTrue(r.get(5) <= 4, "more than four $5 chips is not minimal");
        assertTrue(r.get(1) <= 4, "more than four $1 chips is not minimal");
        assertEquals(amount / 100, r.get(100).intValue(), "must use as many $100 chips as possible");
    }

    @Test
    @DisplayName("R1: consecutive calls on the same instance are independent")
    void repeatedCallsIndependent() {
        ChipColorUp sut = new ChipColorUpImpl();
        Map<Integer, Integer> first = sut.colorUp(137);
        Map<Integer, Integer> second = sut.colorUp(6);
        Map<Integer, Integer> third = sut.colorUp(137);
        assertBreakdown(second, 0, 0, 1, 1);
        assertBreakdown(third, 1, 1, 2, 2);
        assertEquals(first, third);
    }

    // ---------------- R2: exactly four keys ----------------

    @ParameterizedTest(name = "R2: exactly keys 100,25,5,1 for {0}")
    @ValueSource(ints = {0, 1, 5, 25, 100, 137, 200, 3})
    void alwaysExactlyFourKeys(int amount) {
        Map<Integer, Integer> r = colorUp(amount);
        assertEquals(4, r.size());
        assertTrue(r.containsKey(100));
        assertTrue(r.containsKey(25));
        assertTrue(r.containsKey(5));
        assertTrue(r.containsKey(1));
    }

    @Test
    @DisplayName("R2: keys with zero count are present with value 0")
    void zeroCountKeysPresent() {
        Map<Integer, Integer> r = colorUp(100);
        assertEquals(Integer.valueOf(0), r.get(25));
        assertEquals(Integer.valueOf(0), r.get(5));
        assertEquals(Integer.valueOf(0), r.get(1));
    }

    // ---------------- R3: descending iteration order ----------------

    @ParameterizedTest(name = "R3: iteration order 100,25,5,1 for {0}")
    @ValueSource(ints = {0, 1, 4, 5, 25, 99, 100, 137, 1234})
    void iterationOrderDescending(int amount) {
        Map<Integer, Integer> r = colorUp(amount);
        assertEquals(EXPECTED_ORDER, new ArrayList<>(r.keySet()), "keySet order");
        List<Integer> entryKeys = new ArrayList<>();
        for (Map.Entry<Integer, Integer> e : r.entrySet()) {
            entryKeys.add(e.getKey());
        }
        assertEquals(EXPECTED_ORDER, entryKeys, "entrySet order");
    }

    @Test
    @DisplayName("R3: values iterate in key order")
    void valuesIterateInKeyOrder() {
        Map<Integer, Integer> r = colorUp(137);
        assertEquals(Arrays.asList(1, 1, 2, 2), new ArrayList<>(r.values()));
    }

    // ---------------- R4: zero ----------------

    @Test
    @DisplayName("R4: 0 returns all four keys with count 0")
    void zeroAmount() {
        Map<Integer, Integer> r = colorUp(0);
        assertBreakdown(r, 0, 0, 0, 0);
        assertEquals(EXPECTED_ORDER, new ArrayList<>(r.keySet()));
    }

    // ---------------- R5: negative ----------------

    @ParameterizedTest(name = "R5: negative amount {0} throws IllegalArgumentException")
    @ValueSource(ints = {-1, -5, -25, -100, -137, Integer.MIN_VALUE})
    void negativeThrows(int amount) {
        ChipColorUp sut = new ChipColorUpImpl();
        assertThrows(IllegalArgumentException.class, () -> sut.colorUp(amount));
    }

    @Test
    @DisplayName("R5: instance still works after a rejected negative amount")
    void worksAfterException() {
        ChipColorUp sut = new ChipColorUpImpl();
        assertThrows(IllegalArgumentException.class, () -> sut.colorUp(-1));
        assertBreakdown(sut.colorUp(137), 1, 1, 2, 2);
    }
}
```
