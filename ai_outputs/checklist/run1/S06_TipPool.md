Here is a JUnit 5 test class for `TipPoolImpl`. I worked out every expected value by hand from the specification. The tests are grouped by requirement (R1 to R5), and the method names carry the requirement IDs.

How I worked out the main values:

- **R2 example**: pool 100, {A:10, B:20}, total 30. Exact shares are 33.33 and 66.67. The floors are 33 and 66, which leaves 1 cent. B has the larger fraction (.67), so the result is {A:33, B:67}.
- **Exact-half tie**: pool 1, {A:1, B:1}. Both shares are 0.5 and both floor to 0. The 1 leftover cent goes to A by name.
- **Fraction beats name**: pool 99, {Z:49, A:51}. Exact shares are Z 48.51 and A 50.49. The 1 leftover cent goes to Z (.51 > .49), even though A comes first by name.
- **Zero minutes never gets a leftover cent**: pool 1, {A:0, B:1, C:1}. B and C both have fraction .5 and A has fraction 0. The cent goes to B, and A stays at 0.
- **Large values**: pool `Integer.MAX_VALUE`, {A:1, B:1}. Each exact share is 1073741823.5. A gets 1073741824 and B gets 1073741823. The code has to compute `poolCents * minutes` without int overflow, as R1 states it mathematically.

```java
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.Arguments;
import org.junit.jupiter.params.provider.MethodSource;
import org.junit.jupiter.params.provider.ValueSource;

import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.stream.Stream;

import static org.junit.jupiter.api.Assertions.*;

class TipPoolTest {

    private TipPool pool;

    @BeforeEach
    void setUp() {
        pool = new TipPoolImpl();
    }

    // ---------- helpers ----------

    private static Map<String, Integer> minutes(Object... nameMinutePairs) {
        Map<String, Integer> m = new LinkedHashMap<>();
        for (int i = 0; i < nameMinutePairs.length; i += 2) {
            m.put((String) nameMinutePairs[i], (Integer) nameMinutePairs[i + 1]);
        }
        return m;
    }

    private static long sum(Map<String, Integer> shares) {
        long total = 0;
        for (int v : shares.values()) {
            total += v;
        }
        return total;
    }

    // =====================================================================
    // R1 - floored proportional share
    // =====================================================================

    @Test
    @DisplayName("R1: exact division gives exact proportional shares")
    void r1_exactDivisionGivesProportionalShares() {
        // pool 100, total 4 -> 25, 75 with no leftover
        Map<String, Integer> result = pool.distribute(100, minutes("A", 1, "B", 3));
        assertEquals(Map.of("A", 25, "B", 75), result);
    }

    @Test
    @DisplayName("R1: equal minutes and divisible pool give equal shares")
    void r1_equalMinutesDivisiblePoolGivesEqualShares() {
        Map<String, Integer> result = pool.distribute(90, minutes("A", 60, "B", 60, "C", 60));
        assertEquals(Map.of("A", 30, "B", 30, "C", 30), result);
    }

    @Test
    @DisplayName("R1: single employee receives the whole pool")
    void r1_singleEmployeeReceivesWholePool() {
        Map<String, Integer> result = pool.distribute(123, minutes("A", 5));
        assertEquals(Map.of("A", 123), result);
    }

    @Test
    @DisplayName("R1: zero pool gives zero to everyone")
    void r1_zeroPoolGivesZeroToEveryone() {
        Map<String, Integer> result = pool.distribute(0, minutes("A", 1, "B", 2));
        assertEquals(Map.of("A", 0, "B", 0), result);
    }

    @Test
    @DisplayName("R1: floor applied before leftovers - 3 equal shares of 7 -> floors of 2")
    void r1_floorThenLeftover_sevenAmongThree() {
        // 7/3 = 2.333 each, floors 2+2+2=6, leftover 1 -> A (tie, alphabetical)
        Map<String, Integer> result = pool.distribute(7, minutes("A", 1, "B", 1, "C", 1));
        assertEquals(Map.of("A", 3, "B", 2, "C", 2), result);
    }

    @Test
    @DisplayName("R1/R3: large pool does not overflow int arithmetic")
    void r1_largePoolNoOverflow() {
        // MAX/2 = 1073741823.5 each -> floors 1073741823 each, leftover 1 -> A (tie)
        Map<String, Integer> result = pool.distribute(Integer.MAX_VALUE, minutes("A", 1, "B", 1));
        assertEquals(1073741824, result.get("A"));
        assertEquals(1073741823, result.get("B"));
    }

    @Test
    @DisplayName("R1/R3: realistic large pool with full shifts does not overflow")
    void r1_realisticLargePoolNoOverflow() {
        // pool 10_000_000, minutes 600 and 400 -> 6_000_000 and 4_000_000 (product 6e9 > int range)
        Map<String, Integer> result = pool.distribute(10_000_000, minutes("A", 600, "B", 400));
        assertEquals(Map.of("A", 6_000_000, "B", 4_000_000), result);
    }

    // =====================================================================
    // R2 - leftover cents by largest fractional part, ties alphabetical
    // =====================================================================

    @Test
    @DisplayName("R2: specification example pool 100 {A:10,B:20} -> {A:33,B:67}")
    void r2_specExample() {
        Map<String, Integer> result = pool.distribute(100, minutes("A", 10, "B", 20));
        assertEquals(Map.of("A", 33, "B", 67), result);
    }

    @Test
    @DisplayName("R2: leftover cent goes to largest fraction - pool 10 {A:1,B:2} -> {3,7}")
    void r2_leftoverToLargestFraction() {
        // A 3.333 (.333), B 6.667 (.667) -> B gets the cent
        Map<String, Integer> result = pool.distribute(10, minutes("A", 1, "B", 2));
        assertEquals(Map.of("A", 3, "B", 7), result);
    }

    @Test
    @DisplayName("R2: largest fraction wins over alphabetical order")
    void r2_largestFractionBeatsAlphabeticalOrder() {
        // total 100, pool 99: Z 48.51 (.51), A 50.49 (.49) -> Z gets the cent
        Map<String, Integer> result = pool.distribute(99, minutes("Z", 49, "A", 51));
        assertEquals(Map.of("Z", 49, "A", 50), result);
    }

    @Test
    @DisplayName("R2: fraction exactly .5 beats .25")
    void r2_halfFractionBeatsQuarter() {
        // pool 5, total 4: A 1.25, B 1.25, C 2.5 -> floors 1,1,2 leftover 1 -> C
        Map<String, Integer> result = pool.distribute(5, minutes("A", 1, "B", 1, "C", 2));
        assertEquals(Map.of("A", 1, "B", 1, "C", 3), result);
    }

    @Test
    @DisplayName("R2: exact-half tie broken alphabetically - pool 1 {A:1,B:1} -> {1,0}")
    void r2_exactHalfTieBrokenAlphabetically() {
        Map<String, Integer> result = pool.distribute(1, minutes("A", 1, "B", 1));
        assertEquals(Map.of("A", 1, "B", 0), result);
    }

    @Test
    @DisplayName("R2: tie broken alphabetically regardless of insertion order")
    void r2_tieBrokenAlphabeticallyRegardlessOfInsertionOrder() {
        Map<String, Integer> result = pool.distribute(1, minutes("Zoe", 1, "Adam", 1));
        assertEquals(Map.of("Zoe", 0, "Adam", 1), result);
    }

    @Test
    @DisplayName("R2: exact-half tie with odd pool 101 {A:1,B:1} -> {51,50}")
    void r2_exactHalfTieOddPool() {
        Map<String, Integer> result = pool.distribute(101, minutes("A", 1, "B", 1));
        assertEquals(Map.of("A", 51, "B", 50), result);
    }

    @Test
    @DisplayName("R2: two leftover cents among three tied go to the first two alphabetically")
    void r2_twoLeftoversAmongThreeTied() {
        // pool 2, total 3: each 0.667 -> floors 0, leftover 2 -> Amy, Ben
        Map<String, Integer> result = pool.distribute(2, minutes("Cal", 1, "Amy", 1, "Ben", 1));
        assertEquals(Map.of("Amy", 1, "Ben", 1, "Cal", 0), result);
    }

    @Test
    @DisplayName("R2: single leftover among three different fractions goes to the middle employee")
    void r2_singleLeftoverToMiddleFraction() {
        // pool 100, total 7: A 14.2857 (.2857), B 28.5714 (.5714), C 57.1428 (.1428)
        // floors 14+28+57=99 -> leftover 1 -> B
        Map<String, Integer> result = pool.distribute(100, minutes("A", 1, "B", 2, "C", 4));
        assertEquals(Map.of("A", 14, "B", 29, "C", 57), result);
    }

    @Test
    @DisplayName("R2: two leftovers go to the two largest fractions")
    void r2_twoLeftoversToTwoLargestFractions() {
        // pool 100, total 7: A 42.857, B 42.857, C 14.2857 -> floors 42+42+14=98 -> A,B
        Map<String, Integer> result = pool.distribute(100, minutes("A", 3, "B", 3, "C", 1));
        assertEquals(Map.of("A", 43, "B", 43, "C", 14), result);
    }

    @Test
    @DisplayName("R2: each employee gets at most one leftover cent")
    void r2_atMostOneLeftoverCentEach() {
        // pool 2, total 3 (A:1, B:1, C:1): leftover 2 -> 2 different employees, never one with 2
        Map<String, Integer> result = pool.distribute(2, minutes("A", 1, "B", 1, "C", 1));
        for (int v : result.values()) {
            assertTrue(v <= 1, "no employee may receive more than 1 cent here: " + result);
        }
    }

    @Test
    @DisplayName("R2: no leftover when the division is exact")
    void r2_noLeftoverWhenExact() {
        Map<String, Integer> result = pool.distribute(60, minutes("A", 1, "B", 2, "C", 3));
        assertEquals(Map.of("A", 10, "B", 20, "C", 30), result);
    }

    @Test
    @DisplayName("R2: zero-minute employee never gets a leftover cent even if first alphabetically")
    void r2_zeroMinuteEmployeeDoesNotGetLeftover() {
        // pool 1, total 2: A 0 (frac 0), B 0.5, C 0.5 -> leftover 1 -> B
        Map<String, Integer> result = pool.distribute(1, minutes("A", 0, "B", 1, "C", 1));
        assertEquals(Map.of("A", 0, "B", 1, "C", 0), result);
    }

    // =====================================================================
    // R3 - shares sum exactly to poolCents
    // =====================================================================

    static Stream<Arguments> sumCases() {
        return Stream.of(
                Arguments.of(100, minutes("A", 10, "B", 20)),
                Arguments.of(1, minutes("A", 1, "B", 1, "C", 1)),
                Arguments.of(2, minutes("A", 1, "B", 1, "C", 1)),
                Arguments.of(0, minutes("A", 7, "B", 3)),
                Arguments.of(99, minutes("Z", 49, "A", 51)),
                Arguments.of(100, minutes("A", 1, "B", 2, "C", 4)),
                Arguments.of(12345, minutes("A", 17, "B", 0, "C", 233, "D", 91, "E", 5)),
                Arguments.of(999_999, minutes("A", 7, "B", 11, "C", 13)),
                Arguments.of(Integer.MAX_VALUE, minutes("A", 3, "B", 7, "C", 11))
        );
    }

    @ParameterizedTest(name = "R3: pool {0} with {1} sums exactly")
    @MethodSource("sumCases")
    void r3_sharesSumToPool(int poolCents, Map<String, Integer> mins) {
        Map<String, Integer> result = pool.distribute(poolCents, mins);
        assertEquals(poolCents, sum(result));
    }

    @Test
    @DisplayName("R3: many employees with awkward minutes sum exactly to pool")
    void r3_manyEmployeesSumExactly() {
        Map<String, Integer> mins = new HashMap<>();
        for (int i = 0; i < 26; i++) {
            mins.put(String.valueOf((char) ('A' + i)), i * 7 + 1);
        }
        Map<String, Integer> result = pool.distribute(10007, mins);
        assertEquals(10007, sum(result));
    }

    @Test
    @DisplayName("R3: no share is negative")
    void r3_noNegativeShares() {
        Map<String, Integer> result = pool.distribute(12345, minutes("A", 17, "B", 0, "C", 233));
        for (int v : result.values()) {
            assertTrue(v >= 0);
        }
    }

    // =====================================================================
    // R4 - every employee present, zero minutes receive 0
    // =====================================================================

    @Test
    @DisplayName("R4: zero-minute employee is in the result with 0")
    void r4_zeroMinuteEmployeeIncludedWithZero() {
        Map<String, Integer> result = pool.distribute(100, minutes("A", 10, "B", 0));
        assertEquals(Map.of("A", 100, "B", 0), result);
    }

    @Test
    @DisplayName("R4: result has exactly the same keys as the input")
    void r4_resultHasSameKeysAsInput() {
        Map<String, Integer> mins = minutes("Amy", 30, "Ben", 0, "Cal", 45, "Dan", 0);
        Map<String, Integer> result = pool.distribute(500, mins);
        assertEquals(mins.keySet(), result.keySet());
    }

    @Test
    @DisplayName("R4: several zero-minute employees all receive 0")
    void r4_severalZeroMinuteEmployeesReceiveZero() {
        Map<String, Integer> result = pool.distribute(77, minutes("A", 0, "B", 0, "C", 5));
        assertEquals(Map.of("A", 0, "B", 0, "C", 77), result);
    }

    @Test
    @DisplayName("R4: zero pool still lists every employee")
    void r4_zeroPoolListsEveryEmployee() {
        Map<String, Integer> result = pool.distribute(0, minutes("A", 0, "B", 3));
        assertEquals(Map.of("A", 0, "B", 0), result);
    }

    // =====================================================================
    // R5 - invalid input
    // =====================================================================

    @Test
    @DisplayName("R5: negative pool (-1) throws IllegalArgumentException")
    void r5_negativePoolThrows() {
        assertThrows(IllegalArgumentException.class,
                () -> pool.distribute(-1, minutes("A", 10)));
    }

    @Test
    @DisplayName("R5: Integer.MIN_VALUE pool throws IllegalArgumentException")
    void r5_minValuePoolThrows() {
        assertThrows(IllegalArgumentException.class,
                () -> pool.distribute(Integer.MIN_VALUE, minutes("A", 10)));
    }

    @Test
    @DisplayName("R5: pool 0 (boundary) is accepted")
    void r5_zeroPoolAccepted() {
        assertDoesNotThrow(() -> pool.distribute(0, minutes("A", 10)));
    }

    @Test
    @DisplayName("R5: pool 1 (one step inside) is accepted")
    void r5_poolOneAccepted() {
        assertEquals(Map.of("A", 1), pool.distribute(1, minutes("A", 10)));
    }

    @Test
    @DisplayName("R5: null minutes map throws IllegalArgumentException")
    void r5_nullMapThrows() {
        assertThrows(IllegalArgumentException.class,
                () -> pool.distribute(100, null));
    }

    @Test
    @DisplayName("R5: empty minutes map throws IllegalArgumentException")
    void r5_emptyMapThrows() {
        assertThrows(IllegalArgumentException.class,
                () -> pool.distribute(100, new HashMap<>()));
    }

    @Test
    @DisplayName("R5: empty minutes map with zero pool throws IllegalArgumentException")
    void r5_emptyMapZeroPoolThrows() {
        assertThrows(IllegalArgumentException.class,
                () -> pool.distribute(0, new HashMap<>()));
    }

    @ParameterizedTest(name = "R5: negative minutes {0} throws")
    @ValueSource(ints = {-1, -60, Integer.MIN_VALUE})
    void r5_negativeMinutesThrows(int negative) {
        assertThrows(IllegalArgumentException.class,
                () -> pool.distribute(100, minutes("A", 10, "B", negative)));
    }

    @Test
    @DisplayName("R5: negative minutes that would make the total positive still throws")
    void r5_negativeMinutesWithPositiveTotalThrows() {
        // total would be 20 - 1 = 19 > 0, but -1 is still invalid
        assertThrows(IllegalArgumentException.class,
                () -> pool.distribute(100, minutes("A", 20, "B", -1)));
    }

    @Test
    @DisplayName("R5: negative minutes that cancel to total 0 throws")
    void r5_negativeMinutesCancellingToZeroThrows() {
        assertThrows(IllegalArgumentException.class,
                () -> pool.distribute(100, minutes("A", 5, "B", -5)));
    }

    @Test
    @DisplayName("R5: single employee with 0 minutes (total 0) throws")
    void r5_singleZeroMinuteEmployeeThrows() {
        assertThrows(IllegalArgumentException.class,
                () -> pool.distribute(100, minutes("A", 0)));
    }

    @Test
    @DisplayName("R5: all employees with 0 minutes (total 0) throws")
    void r5_allZeroMinutesThrows() {
        assertThrows(IllegalArgumentException.class,
                () -> pool.distribute(100, minutes("A", 0, "B", 0, "C", 0)));
    }

    @Test
    @DisplayName("R5: total 0 with zero pool still throws")
    void r5_totalZeroWithZeroPoolThrows() {
        assertThrows(IllegalArgumentException.class,
                () -> pool.distribute(0, minutes("A", 0, "B", 0)));
    }

    @Test
    @DisplayName("R5: total minutes 1 (one step inside boundary) is accepted")
    void r5_totalOneMinuteAccepted() {
        Map<String, Integer> result = pool.distribute(50, minutes("A", 0, "B", 1));
        assertEquals(Map.of("A", 0, "B", 50), result);
    }

    @Test
    @DisplayName("R5: minutes value 0 (boundary) is accepted when total is positive")
    void r5_zeroMinutesValueAccepted() {
        assertDoesNotThrow(() -> pool.distribute(100, minutes("A", 0, "B", 10)));
    }

    // =====================================================================
    // State and sequences
    // =====================================================================

    @Test
    @DisplayName("Sequence: repeated calls on the same instance give the same result")
    void sequence_repeatedCallsGiveSameResult() {
        Map<String, Integer> mins = minutes("A", 10, "B", 20);
        assertEquals(Map.of("A", 33, "B", 67), pool.distribute(100, mins));
        assertEquals(Map.of("A", 33, "B", 67), pool.distribute(100, mins));
    }

    @Test
    @DisplayName("Sequence: an earlier call does not affect a later different call")
    void sequence_earlierCallDoesNotAffectLaterCall() {
        assertEquals(Map.of("A", 33, "B", 67), pool.distribute(100, minutes("A", 10, "B", 20)));
        assertEquals(Map.of("X", 1, "Y", 0), pool.distribute(1, minutes("X", 1, "Y", 1)));
        assertEquals(Map.of("A", 3, "B", 2, "C", 2), pool.distribute(7, minutes("A", 1, "B", 1, "C", 1)));
    }

    @Test
    @DisplayName("Sequence: instance still works correctly after a rejected call")
    void sequence_worksAfterRejectedCall() {
        assertEquals(Map.of("A", 33, "B", 67), pool.distribute(100, minutes("A", 10, "B", 20)));
        assertThrows(IllegalArgumentException.class,
                () -> pool.distribute(-5, minutes("A", 10, "B", 20)));
        assertThrows(IllegalArgumentException.class,
                () -> pool.distribute(100, minutes("A", 0, "B", 0)));
        assertEquals(Map.of("A", 33, "B", 67), pool.distribute(100, minutes("A", 10, "B", 20)));
    }
}
```

Assumptions I made from the specification:

- **Large pools**: R1 is written as plain maths, so the overflow tests expect the code to work it out without int overflow, for example by using `long`. If you don't want that requirement, remove `r1_largePoolNoOverflow`, `r1_realisticLargePoolNoOverflow` and the `Integer.MAX_VALUE` row in `sumCases`.
- **Name ordering**: all names in one test use the same letter case, so it doesn't matter whether "alphabetical" means case-sensitive or not.
- **Not tested**: null keys, null minute values, and whether the input map is changed. The specification says nothing about these.
