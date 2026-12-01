Here is my checklist work, followed by the test class.

**Expected values, worked out by hand from the spec**

| Case | Exact shares | Floors | Leftover goes to | Result |
|---|---|---|---|---|
| Spec example: pool 100, {A:10, B:20} | 33.333, 66.667 | 33, 66 | B (.667) | {A:33, B:67} |
| pool 90, {A:10, B:20} | 30, 60 | 30, 60 | none | {A:30, B:60} |
| pool 11, {A:9, B:3} | 8.25, 2.75 | 8, 2 | B (.75 beats .25, even though B has the smaller share and comes later alphabetically) | {A:8, B:3} |
| pool 3, {A:1, B:1} (exact half, tie) | 1.5, 1.5 | 1, 1 | A (alphabetical) | {A:2, B:1} |
| pool 1, {Zoe:1, Adam:1}, Zoe inserted first | 0.5, 0.5 | 0, 0 | Adam | {Adam:1, Zoe:0} |
| pool 1, {A:49, B:51} | 0.49, 0.51 | 0, 0 | B | {A:0, B:1} |
| pool 1, {A:51, B:49} | 0.51, 0.49 | 0, 0 | A | {A:1, B:0} |
| pool 1, {A:500, B:501} | 0.4995, 0.5005 | 0, 0 | B | {A:0, B:1} |
| pool 10, {A:1, B:1, C:1} | 3.333 x3 | 3, 3, 3 | A | {A:4, B:3, C:3} |
| pool 2, {A:1, B:1, C:1} | 0.667 x3 | 0, 0, 0 | A, B | {A:1, B:1, C:0} |
| pool 3, {A:1, B:1, C:1, D:1} | 0.75 x4 | 0 x4 | A, B, C | {A:1, B:1, C:1, D:0} |
| pool 10, {A:1, B:1, C:1, D:3} | 1.667 x3, 5.0 | 1, 1, 1, 5 | A, B | {A:2, B:2, C:1, D:5} |
| pool 25000, {Alice:480, Bob:360, Carol:300} | 10526.316, 7894.737, 6578.947 | 10526, 7894, 6578 | Carol, Bob | {Alice:10526, Bob:7895, Carol:6579} |
| pool 100, {A:0, B:10} | 0, 100 | 0, 100 | none | {A:0, B:100} |
| pool 1, {A:0, B:1, C:1} | 0, 0.5, 0.5 | 0, 0, 0 | B (A's fraction is 0) | {A:0, B:1, C:0} |
| pool 0, {A:10, B:20} | 0, 0 | 0, 0 | none | {A:0, B:0} |
| pool 12345, {A:7} | 12345 | 12345 | none | {A:12345} |
| pool Integer.MAX_VALUE, {A:1, B:1} | 1073741823.5 x2 | 1073741823 x2 | A | {A:1073741824, B:1073741823} |

**Boundaries:** poolCents = -1 (rejected), 0 (accepted), 1. Minutes = -1 (rejected), 0 (accepted as long as the total is above 0). Total minutes = 0 (rejected).

**Invalid input (R5):** negative pool, null map, empty map, a negative minutes value, total minutes of 0. Each one is checked with `assertThrows(IllegalArgumentException.class, ...)`.

**State:** `TipPool` has no state the spec describes, so I check that repeated calls on one instance give the same answer and that a rejected call does not affect the next valid call.

**Not assumed:** the spec says nothing about null names or null minutes values, upper limits on minutes, or whether the input map may be changed. There are no tests for those.

```java
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;

import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.Map;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

class TipPoolTest {

    private TipPool pool;

    @BeforeEach
    void setUp() {
        pool = new TipPoolImpl();
    }

    /** Builds an insertion-ordered map from alternating name/minutes pairs. */
    private static Map<String, Integer> minutes(Object... pairs) {
        Map<String, Integer> m = new LinkedHashMap<>();
        for (int i = 0; i < pairs.length; i += 2) {
            m.put((String) pairs[i], (Integer) pairs[i + 1]);
        }
        return m;
    }

    private static int sum(Map<String, Integer> shares) {
        long total = 0;
        for (int v : shares.values()) {
            total += v;
        }
        return (int) total;
    }

    // ---------------------------------------------------------------
    // R1 - floored proportional share
    // ---------------------------------------------------------------

    @Test
    @DisplayName("R1: shares that divide exactly are just the proportional amounts")
    void r1_exactDivisionGivesProportionalShares() {
        // 90*10/30 = 30, 90*20/30 = 60
        assertEquals(Map.of("A", 30, "B", 60), pool.distribute(90, minutes("A", 10, "B", 20)));
    }

    @Test
    @DisplayName("R1: an employee who gets no leftover cent receives exactly the floored share")
    void r1_employeeWithoutLeftoverGetsFloor() {
        // A: 11*9/12 = 8.25 -> floor 8; the leftover cent goes to B (.75), so A stays at 8
        Map<String, Integer> result = pool.distribute(11, minutes("A", 9, "B", 3));
        assertEquals(8, result.get("A"));
    }

    @Test
    @DisplayName("R1: one employee receives the whole pool")
    void r1_singleEmployeeGetsWholePool() {
        assertEquals(Map.of("A", 12345), pool.distribute(12345, minutes("A", 7)));
    }

    @Test
    @DisplayName("R1/R3: a realistic end-of-night split is computed exactly")
    void r1_r2_realisticNight() {
        // total 1140; exact 10526.316 / 7894.737 / 6578.947; floors sum 24998; leftover 2 -> Carol, Bob
        Map<String, Integer> result = pool.distribute(25000,
                minutes("Alice", 480, "Bob", 360, "Carol", 300));
        assertEquals(Map.of("Alice", 10526, "Bob", 7895, "Carol", 6579), result);
    }

    @Test
    @DisplayName("R1/R2: the largest pool (Integer.MAX_VALUE) is split without overflow")
    void r1_maximumPoolDoesNotOverflow() {
        // exact 1073741823.5 each; floors 1073741823 each; 1 leftover -> A (tie, alphabetical)
        Map<String, Integer> result = pool.distribute(Integer.MAX_VALUE, minutes("A", 1, "B", 1));
        assertEquals(Map.of("A", 1073741824, "B", 1073741823), result);
    }

    // ---------------------------------------------------------------
    // R2 - leftover cents by largest fractional part, ties alphabetical
    // ---------------------------------------------------------------

    @Test
    @DisplayName("R2: spec example pool 100, {A:10, B:20} -> {A:33, B:67}")
    void r2_specExample() {
        assertEquals(Map.of("A", 33, "B", 67), pool.distribute(100, minutes("A", 10, "B", 20)));
    }

    @Test
    @DisplayName("R2: the leftover goes to the largest fraction even when that is the smaller share and later name")
    void r2_largestFractionWinsOverShareSizeAndName() {
        // A 8.25, B 2.75 -> B gets the cent
        assertEquals(Map.of("A", 8, "B", 3), pool.distribute(11, minutes("A", 9, "B", 3)));
    }

    @Test
    @DisplayName("R2: exact halves tie and the cent goes to the alphabetically first name")
    void r2_exactHalfTieGoesToAlphabeticallyFirst() {
        // 1.5 and 1.5 -> A
        assertEquals(Map.of("A", 2, "B", 1), pool.distribute(3, minutes("A", 1, "B", 1)));
    }

    @Test
    @DisplayName("R2: the alphabetical tie-break does not depend on insertion order")
    void r2_tieBreakIgnoresInsertionOrder() {
        // Zoe inserted first; both 0.5 -> Adam gets the cent
        assertEquals(Map.of("Adam", 1, "Zoe", 0), pool.distribute(1, minutes("Zoe", 1, "Adam", 1)));
    }

    @Test
    @DisplayName("R2: a fraction just above .5 beats one just below .5 (later name wins)")
    void r2_justAboveHalfBeatsJustBelowHalf_laterName() {
        // A 0.49, B 0.51 -> B
        assertEquals(Map.of("A", 0, "B", 1), pool.distribute(1, minutes("A", 49, "B", 51)));
    }

    @Test
    @DisplayName("R2: a fraction just above .5 beats one just below .5 (earlier name wins)")
    void r2_justAboveHalfBeatsJustBelowHalf_earlierName() {
        // A 0.51, B 0.49 -> A
        assertEquals(Map.of("A", 1, "B", 0), pool.distribute(1, minutes("A", 51, "B", 49)));
    }

    @Test
    @DisplayName("R2: fractions that differ only slightly around .5 are still ordered correctly")
    void r2_veryCloseFractionsAroundHalf() {
        // A 0.4995, B 0.5005 -> B
        assertEquals(Map.of("A", 0, "B", 1), pool.distribute(1, minutes("A", 500, "B", 501)));
    }

    @Test
    @DisplayName("R2: one leftover cent among three equal fractions goes to the first name")
    void r2_oneLeftoverAmongThreeEqualFractions() {
        // 3.333 each; leftover 1 -> A
        assertEquals(Map.of("A", 4, "B", 3, "C", 3), pool.distribute(10, minutes("A", 1, "B", 1, "C", 1)));
    }

    @Test
    @DisplayName("R2: two leftover cents among three equal fractions go to the first two names")
    void r2_twoLeftoversAmongThreeEqualFractions() {
        // 0.667 each; leftover 2 -> A, B
        assertEquals(Map.of("A", 1, "B", 1, "C", 0), pool.distribute(2, minutes("A", 1, "B", 1, "C", 1)));
    }

    @Test
    @DisplayName("R2: three leftover cents among four equal fractions, one cent each in alphabetical order")
    void r2_threeLeftoversAmongFourEqualFractions() {
        // 0.75 each; leftover 3 -> A, B, C
        assertEquals(Map.of("A", 1, "B", 1, "C", 1, "D", 0),
                pool.distribute(3, minutes("D", 1, "C", 1, "B", 1, "A", 1)));
    }

    @Test
    @DisplayName("R2: an employee whose share is exact gets no leftover cent")
    void r2_exactShareGetsNoLeftover() {
        // A,B,C 1.667 each, D 5.0; floors 1,1,1,5; leftover 2 -> A, B
        assertEquals(Map.of("A", 2, "B", 2, "C", 1, "D", 5),
                pool.distribute(10, minutes("A", 1, "B", 1, "C", 1, "D", 3)));
    }

    @Test
    @DisplayName("R2/R4: a 0-minute employee (fraction 0) gets no leftover even if alphabetically first")
    void r2_zeroMinuteEmployeeNeverGetsLeftover() {
        // A 0, B 0.5, C 0.5; leftover 1 -> B
        assertEquals(Map.of("A", 0, "B", 1, "C", 0), pool.distribute(1, minutes("A", 0, "B", 1, "C", 1)));
    }

    // ---------------------------------------------------------------
    // R3 - shares sum to poolCents
    // ---------------------------------------------------------------

    @Test
    @DisplayName("R3: shares add up to the pool for the spec example")
    void r3_sumEqualsPool_specExample() {
        assertEquals(100, sum(pool.distribute(100, minutes("A", 10, "B", 20))));
    }

    @Test
    @DisplayName("R3: shares add up to the pool when the leftover is spread over several employees")
    void r3_sumEqualsPool_manyLeftovers() {
        assertEquals(9999, sum(pool.distribute(9999,
                minutes("A", 7, "B", 13, "C", 29, "D", 1, "E", 50))));
    }

    @ParameterizedTest(name = "pool = {0}")
    @ValueSource(ints = {0, 1, 2, 3, 99, 100, 101, 1000, 123457})
    @DisplayName("R3: shares add up to the pool for a range of pool sizes")
    void r3_sumEqualsPool_variousPools(int poolCents) {
        assertEquals(poolCents, sum(pool.distribute(poolCents, minutes("A", 3, "B", 7, "C", 11))));
    }

    @Test
    @DisplayName("R3: poolCents = 0 (boundary) gives everyone 0")
    void r3_zeroPoolGivesAllZero() {
        assertEquals(Map.of("A", 0, "B", 0), pool.distribute(0, minutes("A", 10, "B", 20)));
    }

    @Test
    @DisplayName("R3: poolCents = 1 gives the single cent to one employee")
    void r3_onePoolCent() {
        // A 1/3 = .333, B 2/3 = .667 -> B
        assertEquals(Map.of("A", 0, "B", 1), pool.distribute(1, minutes("A", 10, "B", 20)));
    }

    // ---------------------------------------------------------------
    // R4 - every employee present, 0-minute employees get 0
    // ---------------------------------------------------------------

    @Test
    @DisplayName("R4: a 0-minute employee is in the result with 0")
    void r4_zeroMinuteEmployeeIncludedWithZero() {
        assertEquals(Map.of("A", 0, "B", 100), pool.distribute(100, minutes("A", 0, "B", 10)));
    }

    @Test
    @DisplayName("R4: the result has exactly the same keys as the input")
    void r4_resultContainsExactlyInputKeys() {
        Map<String, Integer> input = minutes("Alice", 120, "Bob", 0, "Carol", 45, "Dan", 0);
        Map<String, Integer> result = pool.distribute(500, input);
        assertNotNull(result);
        assertEquals(input.keySet(), result.keySet());
    }

    @Test
    @DisplayName("R4: several 0-minute employees all receive 0")
    void r4_multipleZeroMinuteEmployees() {
        Map<String, Integer> result = pool.distribute(777, minutes("A", 0, "B", 0, "C", 60, "D", 0));
        assertEquals(Map.of("A", 0, "B", 0, "C", 777, "D", 0), result);
    }

    @Test
    @DisplayName("R4: a HashMap input (not ordered) gives the same result")
    void r4_hashMapInputWorks() {
        Map<String, Integer> input = new HashMap<>();
        input.put("B", 20);
        input.put("A", 10);
        assertEquals(Map.of("A", 33, "B", 67), pool.distribute(100, input));
    }

    // ---------------------------------------------------------------
    // R5 - invalid input
    // ---------------------------------------------------------------

    @Test
    @DisplayName("R5: poolCents = -1 (just outside the boundary) throws IllegalArgumentException")
    void r5_negativePoolMinusOneThrows() {
        assertThrows(IllegalArgumentException.class, () -> pool.distribute(-1, minutes("A", 10)));
    }

    @Test
    @DisplayName("R5: poolCents = Integer.MIN_VALUE throws IllegalArgumentException")
    void r5_minIntPoolThrows() {
        assertThrows(IllegalArgumentException.class,
                () -> pool.distribute(Integer.MIN_VALUE, minutes("A", 10)));
    }

    @Test
    @DisplayName("R5: a null minutesWorked map throws IllegalArgumentException")
    void r5_nullMapThrows() {
        assertThrows(IllegalArgumentException.class, () -> pool.distribute(100, null));
    }

    @Test
    @DisplayName("R5: an empty minutesWorked map throws IllegalArgumentException")
    void r5_emptyMapThrows() {
        assertThrows(IllegalArgumentException.class, () -> pool.distribute(100, new HashMap<>()));
    }

    @Test
    @DisplayName("R5: an empty map with poolCents 0 still throws IllegalArgumentException")
    void r5_emptyMapWithZeroPoolThrows() {
        assertThrows(IllegalArgumentException.class, () -> pool.distribute(0, new HashMap<>()));
    }

    @Test
    @DisplayName("R5: a minutes value of -1 throws IllegalArgumentException")
    void r5_negativeMinutesThrows() {
        assertThrows(IllegalArgumentException.class,
                () -> pool.distribute(100, minutes("A", 10, "B", -1)));
    }

    @Test
    @DisplayName("R5: a negative minutes value throws even when the total is still positive")
    void r5_negativeMinutesWithPositiveTotalThrows() {
        // total = 50 + (-1) = 49 > 0, but negative minutes are invalid on their own
        assertThrows(IllegalArgumentException.class,
                () -> pool.distribute(100, minutes("A", 50, "B", -1)));
    }

    @Test
    @DisplayName("R5: a single employee with 0 minutes (total 0) throws IllegalArgumentException")
    void r5_singleZeroMinutesThrows() {
        assertThrows(IllegalArgumentException.class, () -> pool.distribute(100, minutes("A", 0)));
    }

    @Test
    @DisplayName("R5: all employees with 0 minutes (total 0) throws IllegalArgumentException")
    void r5_allZeroMinutesThrows() {
        assertThrows(IllegalArgumentException.class,
                () -> pool.distribute(100, minutes("A", 0, "B", 0, "C", 0)));
    }

    @Test
    @DisplayName("R5: total 0 with poolCents 0 still throws IllegalArgumentException")
    void r5_zeroTotalWithZeroPoolThrows() {
        assertThrows(IllegalArgumentException.class, () -> pool.distribute(0, minutes("A", 0)));
    }

    @Test
    @DisplayName("R5 boundary: total minutes of 1 (just inside) is accepted")
    void r5_totalMinutesOneAccepted() {
        assertEquals(Map.of("A", 0, "B", 50), pool.distribute(50, minutes("A", 0, "B", 1)));
    }

    // ---------------------------------------------------------------
    // Sequences of calls on one instance
    // ---------------------------------------------------------------

    @Test
    @DisplayName("Sequence: repeated calls on the same instance give the same result")
    void sequence_repeatedCallsAreConsistent() {
        Map<String, Integer> first = pool.distribute(100, minutes("A", 10, "B", 20));
        assertEquals(Map.of("A", 33, "B", 67), first);
        Map<String, Integer> second = pool.distribute(100, minutes("A", 10, "B", 20));
        assertEquals(Map.of("A", 33, "B", 67), second);
    }

    @Test
    @DisplayName("Sequence: an earlier call with different staff does not affect a later call")
    void sequence_differentCallsAreIndependent() {
        assertEquals(Map.of("X", 500), pool.distribute(500, minutes("X", 60)));
        Map<String, Integer> result = pool.distribute(3, minutes("A", 1, "B", 1));
        assertEquals(Map.of("A", 2, "B", 1), result);
        assertTrue(!result.containsKey("X"));
    }

    @Test
    @DisplayName("Sequence: a valid call still works after a rejected call")
    void sequence_validCallAfterRejectedCall() {
        assertThrows(IllegalArgumentException.class, () -> pool.distribute(-5, minutes("A", 10)));
        assertEquals(Map.of("A", 33, "B", 67), pool.distribute(100, minutes("A", 10, "B", 20)));
        assertThrows(IllegalArgumentException.class, () -> pool.distribute(100, minutes("A", 0)));
        assertEquals(Map.of("A", 2, "B", 1), pool.distribute(3, minutes("A", 1, "B", 1)));
    }
}
```
