Here is a JUnit 5 test suite for `TipPoolImpl` covering R1–R5: the floored proportional shares, how leftover cents go out (largest fractional part first, alphabetical tie-break), the exact-sum guarantee, keeping employees with 0 minutes, and every illegal-argument case. It also includes a large-value case that catches `int` overflow in `poolCents * minutes`, plus a randomized property check.

```java
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;

import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Random;
import java.util.TreeMap;

import static org.junit.jupiter.api.Assertions.*;

class TipPoolTest {

    private Map<String, Integer> distribute(int pool, Map<String, Integer> minutes) {
        return new TipPoolImpl().distribute(pool, minutes);
    }

    private static Map<String, Integer> map(Object... kv) {
        Map<String, Integer> m = new LinkedHashMap<>();
        for (int i = 0; i < kv.length; i += 2) {
            m.put((String) kv[i], (Integer) kv[i + 1]);
        }
        return m;
    }

    private static int sum(Map<String, Integer> m) {
        int s = 0;
        for (int v : m.values()) s += v;
        return s;
    }

    // ---------------- R1: floored proportional shares ----------------

    @Test
    @DisplayName("R1: exact division gives exact proportional shares")
    void exactDivision() {
        assertEquals(map("A", 30, "B", 60), distribute(90, map("A", 10, "B", 20)));
    }

    @Test
    @DisplayName("R1: single employee receives the entire pool")
    void singleEmployee() {
        assertEquals(map("Solo", 12345), distribute(12345, map("Solo", 480)));
    }

    @Test
    @DisplayName("R1: equal minutes with divisible pool split evenly")
    void equalSplit() {
        assertEquals(map("A", 25, "B", 25, "C", 25, "D", 25),
                distribute(100, map("A", 60, "B", 60, "C", 60, "D", 60)));
    }

    @Test
    @DisplayName("R1: large values do not overflow (pool * minutes exceeds int range)")
    void largeValuesNoOverflow() {
        // 1_000_000 * 3000 = 3_000_000_000 > Integer.MAX_VALUE
        assertEquals(map("A", 750_000, "B", 250_000),
                distribute(1_000_000, map("A", 3000, "B", 1000)));
    }

    @Test
    @DisplayName("R1: large values with remainder still sum correctly")
    void largeValuesWithRemainder() {
        Map<String, Integer> result = distribute(1_000_001, map("A", 3000, "B", 1000, "C", 2000));
        // exact: A 500000.5, B 166666.833.., C 333333.666..
        // floors: 500000 + 166666 + 333333 = 999999, leftover 2 -> B (.833), C (.667)
        assertEquals(map("A", 500_000, "B", 166_667, "C", 333_334), result);
    }

    // ---------------- R2: leftover distribution ----------------

    @Test
    @DisplayName("R2: spec example pool 100, {A:10, B:20} -> {A:33, B:67}")
    void specExample() {
        assertEquals(map("A", 33, "B", 67), distribute(100, map("A", 10, "B", 20)));
    }

    @Test
    @DisplayName("R2: largest fractional part wins over alphabetical order")
    void largestFractionBeatsAlphabet() {
        // A 3.333, B 6.667 -> leftover 1 goes to B
        assertEquals(map("A", 3, "B", 7), distribute(10, map("A", 1, "B", 2)));
    }

    @Test
    @DisplayName("R2: multiple leftover cents go in descending fractional order")
    void multipleLeftoversByFraction() {
        // total 6: A 2.833, B 5.667, C 8.5 ; floors 2+5+8=15, leftover 2 -> A, B
        assertEquals(map("A", 3, "B", 6, "C", 8), distribute(17, map("A", 1, "B", 2, "C", 3)));
    }

    @Test
    @DisplayName("R2: ties on fractional part broken alphabetically")
    void tieBrokenAlphabetically() {
        assertEquals(map("A", 34, "B", 33, "C", 33), distribute(100, map("A", 10, "B", 10, "C", 10)));
    }

    @Test
    @DisplayName("R2: alphabetical tie-break independent of input map order")
    void tieBreakIndependentOfInsertionOrder() {
        Map<String, Integer> input = new LinkedHashMap<>();
        input.put("Zoe", 30);
        input.put("Mia", 30);
        input.put("Adam", 30);
        Map<String, Integer> result = distribute(100, input);
        assertEquals(34, result.get("Adam"));
        assertEquals(33, result.get("Mia"));
        assertEquals(33, result.get("Zoe"));
    }

    @Test
    @DisplayName("R2: two leftovers on a three-way tie go to first two alphabetically")
    void twoLeftoversThreeWayTie() {
        // each 0.667 -> floors 0, leftover 2 -> A, B
        assertEquals(map("A", 1, "B", 1, "C", 0), distribute(2, map("C", 1, "B", 1, "A", 1)));
    }

    @Test
    @DisplayName("R2: tie on smaller fraction resolved alphabetically after larger fraction")
    void tieAmongLowerFractions() {
        // total 7: A,B,C = 14.2857 each, D = 57.142857 ; floors 99, leftover 1 -> A
        assertEquals(map("A", 15, "B", 14, "C", 14, "D", 57),
                distribute(100, map("A", 1, "B", 1, "C", 1, "D", 4)));
    }

    @Test
    @DisplayName("R2: zero-minute employee never takes a leftover cent despite alphabetical priority")
    void zeroMinuteEmployeeGetsNoLeftover() {
        // B 0.5, C 0.5, A 0 -> leftover 1 goes to B
        assertEquals(map("A", 0, "B", 1, "C", 0), distribute(1, map("A", 0, "B", 1, "C", 1)));
    }

    @Test
    @DisplayName("R2: an employee with a zero fraction does not receive a leftover cent")
    void zeroFractionNoLeftover() {
        // total 4: A 2.5, B 2.5, C 5.0 ; floors 2+2+5=9, leftover 1 -> A (C's fraction is 0)
        assertEquals(map("A", 3, "B", 2, "C", 5), distribute(10, map("A", 1, "B", 1, "C", 2)));
    }

    @Test
    @DisplayName("R2: fractions compared precisely, not by rounding")
    void preciseFractionComparison() {
        // total 1000: A 333/1000 * 1000 = 333.0? use pool 1 for clear fractions
        // pool 1, minutes A 333, B 334, C 333 -> B (0.334) > A,C (0.333)
        assertEquals(map("A", 0, "B", 1, "C", 0), distribute(1, map("A", 333, "B", 334, "C", 333)));
    }

    // ---------------- R3: sum equals pool ----------------

    @Test
    @DisplayName("R3: zero pool gives everyone zero")
    void zeroPool() {
        assertEquals(map("A", 0, "B", 0), distribute(0, map("A", 10, "B", 20)));
    }

    @ParameterizedTest
    @ValueSource(ints = {1, 2, 3, 7, 99, 100, 101, 997, 10_000, 123_457})
    @DisplayName("R3: shares always sum to pool")
    void sumsToPool(int pool) {
        Map<String, Integer> minutes = map("A", 17, "B", 23, "C", 5, "D", 41, "E", 0, "F", 13);
        assertEquals(pool, sum(distribute(pool, minutes)));
    }

    @Test
    @DisplayName("R1-R3 property: each share is floor or floor+1, sums to pool, leftover order respected")
    void randomizedProperties() {
        Random rnd = new Random(42);
        for (int iter = 0; iter < 500; iter++) {
            int n = 1 + rnd.nextInt(8);
            Map<String, Integer> minutes = new HashMap<>();
            for (int i = 0; i < n; i++) {
                minutes.put("E" + (char) ('A' + i), rnd.nextInt(600));
            }
            if (minutes.values().stream().mapToInt(Integer::intValue).sum() == 0) {
                minutes.put("EA", 1);
            }
            int pool = rnd.nextInt(100_000);
            long total = minutes.values().stream().mapToLong(Integer::longValue).sum();

            Map<String, Integer> result = distribute(pool, minutes);
            assertEquals(minutes.keySet(), result.keySet());
            assertEquals(pool, sum(result));

            // compute expected via exact integer arithmetic
            TreeMap<String, Integer> sorted = new TreeMap<>(minutes);
            Map<String, Integer> expected = new HashMap<>();
            Map<String, Long> remainders = new HashMap<>();
            int floorSum = 0;
            for (Map.Entry<String, Integer> e : sorted.entrySet()) {
                long num = (long) pool * e.getValue();
                int f = (int) (num / total);
                expected.put(e.getKey(), f);
                remainders.put(e.getKey(), num % total);
                floorSum += f;
            }
            int leftover = pool - floorSum;
            java.util.List<String> order = new java.util.ArrayList<>(sorted.keySet());
            order.sort((a, b) -> {
                int c = Long.compare(remainders.get(b), remainders.get(a));
                return c != 0 ? c : a.compareTo(b);
            });
            for (int i = 0; i < leftover; i++) {
                String k = order.get(i);
                expected.put(k, expected.get(k) + 1);
            }
            assertEquals(expected, result, "pool=" + pool + " minutes=" + minutes);
        }
    }

    // ---------------- R4: every employee present ----------------

    @Test
    @DisplayName("R4: employee with zero minutes is included and receives 0")
    void zeroMinuteEmployeeIncluded() {
        Map<String, Integer> result = distribute(100, map("A", 10, "B", 0));
        assertEquals(2, result.size());
        assertTrue(result.containsKey("B"));
        assertEquals(0, result.get("B"));
        assertEquals(100, result.get("A"));
    }

    @Test
    @DisplayName("R4: result has exactly the input keys")
    void resultHasSameKeys() {
        Map<String, Integer> minutes = map("Ana", 120, "Ben", 0, "Cal", 45, "Dee", 300);
        Map<String, Integer> result = distribute(5000, minutes);
        assertEquals(minutes.keySet(), result.keySet());
        assertEquals(0, result.get("Ben"));
    }

    @Test
    @DisplayName("R4: multiple zero-minute employees all included with 0")
    void multipleZeroMinuteEmployees() {
        assertEquals(map("A", 0, "B", 50, "C", 0, "D", 0), distribute(50, map("A", 0, "B", 7, "C", 0, "D", 0)));
    }

    // ---------------- R5: validation ----------------

    @Test
    @DisplayName("R5: negative pool throws")
    void negativePoolThrows() {
        assertThrows(IllegalArgumentException.class, () -> distribute(-1, map("A", 10)));
    }

    @Test
    @DisplayName("R5: very negative pool throws")
    void minIntPoolThrows() {
        assertThrows(IllegalArgumentException.class, () -> distribute(Integer.MIN_VALUE, map("A", 10)));
    }

    @Test
    @DisplayName("R5: null map throws")
    void nullMapThrows() {
        assertThrows(IllegalArgumentException.class, () -> distribute(100, null));
    }

    @Test
    @DisplayName("R5: empty map throws")
    void emptyMapThrows() {
        assertThrows(IllegalArgumentException.class, () -> distribute(100, new HashMap<>()));
    }

    @Test
    @DisplayName("R5: empty map with zero pool throws")
    void emptyMapZeroPoolThrows() {
        assertThrows(IllegalArgumentException.class, () -> distribute(0, new HashMap<>()));
    }

    @Test
    @DisplayName("R5: negative minutes throws")
    void negativeMinutesThrows() {
        assertThrows(IllegalArgumentException.class, () -> distribute(100, map("A", 10, "B", -5)));
    }

    @Test
    @DisplayName("R5: negative minutes throws even when total is positive")
    void negativeMinutesWithPositiveTotalThrows() {
        assertThrows(IllegalArgumentException.class, () -> distribute(100, map("A", 100, "B", -1)));
    }

    @Test
    @DisplayName("R5: negative minutes throws even when total is zero")
    void negativeMinutesCancellingThrows() {
        assertThrows(IllegalArgumentException.class, () -> distribute(100, map("A", 5, "B", -5)));
    }

    @Test
    @DisplayName("R5: total minutes zero throws")
    void zeroTotalMinutesThrows() {
        assertThrows(IllegalArgumentException.class, () -> distribute(100, map("A", 0, "B", 0)));
    }

    @Test
    @DisplayName("R5: total minutes zero throws even with zero pool")
    void zeroTotalMinutesZeroPoolThrows() {
        assertThrows(IllegalArgumentException.class, () -> distribute(0, map("A", 0)));
    }

    @Test
    @DisplayName("R5: zero pool with positive minutes is valid")
    void zeroPoolIsValid() {
        assertDoesNotThrow(() -> distribute(0, map("A", 1)));
    }
}
```

Notes on assumptions:
- Names are compared with natural `String` ordering, and all test names use the same capitalization so case-sensitivity never matters.
- The overflow tests (`largeValuesNoOverflow`, `largeValuesWithRemainder`) assume the implementation is expected to compute `poolCents * minutes` correctly even when the product is larger than `Integer.MAX_VALUE`, because R1 defines the share mathematically. If the reference implementation multiplies in plain `int`, those two tests will fail. That would be a real bug, not a test error.
- The randomized test builds its expected results with exact integer remainders rather than floating-point fractions, so precision issues can't affect it.
