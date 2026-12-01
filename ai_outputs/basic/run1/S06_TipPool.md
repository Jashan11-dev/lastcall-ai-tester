Here is a JUnit 5 test suite for `TipPoolImpl`. It covers each requirement (R1–R5) and some edge cases: tie-breaking by name, employees with zero minutes, exact comparison of fractional parts, and large amounts that would overflow `int` in `poolCents * minutes`.

```java
import static org.junit.jupiter.api.Assertions.*;

import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.stream.Stream;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Nested;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.Arguments;
import org.junit.jupiter.params.provider.MethodSource;
import org.junit.jupiter.params.provider.ValueSource;

class TipPoolTest {

    private final TipPool pool = new TipPoolImpl();

    // ---------- helpers ----------

    private static Map<String, Integer> map(Object... kv) {
        Map<String, Integer> m = new LinkedHashMap<>();
        for (int i = 0; i < kv.length; i += 2) {
            m.put((String) kv[i], (Integer) kv[i + 1]);
        }
        return m;
    }

    private static int sum(Map<String, Integer> m) {
        int s = 0;
        for (int v : m.values()) {
            s += v;
        }
        return s;
    }

    // ---------- R1: floored proportional shares ----------

    @Nested
    @DisplayName("R1 - floored proportional shares")
    class FlooredShares {

        @Test
        void evenSplitWithNoRemainder() {
            assertEquals(map("A", 50, "B", 50), pool.distribute(100, map("A", 60, "B", 60)));
        }

        @Test
        void proportionalSplitWithNoRemainder() {
            assertEquals(map("A", 1, "B", 2, "C", 4), pool.distribute(7, map("A", 1, "B", 2, "C", 4)));
        }

        @Test
        void unequalProportionalSplit() {
            // total 6: A 25, B 25, C 50
            assertEquals(map("A", 2500, "B", 2500, "C", 5000),
                    pool.distribute(10000, map("A", 30, "B", 30, "C", 60)));
        }

        @Test
        void singleEmployeeGetsEverything() {
            assertEquals(map("Solo", 12345), pool.distribute(12345, map("Solo", 480)));
        }

        @Test
        void zeroPoolGivesEveryoneZero() {
            assertEquals(map("A", 0, "B", 0, "C", 0), pool.distribute(0, map("A", 10, "B", 20, "C", 30)));
        }
    }

    // ---------- R2: leftover cents ----------

    @Nested
    @DisplayName("R2 - leftover cents by largest fractional part, ties alphabetical")
    class Leftovers {

        @Test
        void specExample() {
            // exact: A 33.33, B 66.67 -> B gets the leftover cent
            assertEquals(map("A", 33, "B", 67), pool.distribute(100, map("A", 10, "B", 20)));
        }

        @Test
        void largestFractionWinsEvenIfAlphabeticallyLater() {
            // exact: A 3.333, B 6.667 -> B gets the leftover
            assertEquals(map("A", 3, "B", 7), pool.distribute(10, map("A", 1, "B", 2)));
        }

        @Test
        void smallerShareCanHaveLargerFraction() {
            // total 7: A 4.2857, B 4.2857, C 1.4286 -> C has largest fraction
            assertEquals(map("A", 4, "B", 4, "C", 2), pool.distribute(10, map("A", 3, "B", 3, "C", 1)));
        }

        @Test
        void tieBrokenAlphabetically() {
            // 33.33 each, one leftover -> A
            assertEquals(map("A", 34, "B", 33, "C", 33), pool.distribute(100, map("A", 1, "B", 1, "C", 1)));
        }

        @Test
        void tieBrokenAlphabeticallyRegardlessOfInsertionOrder() {
            Map<String, Integer> in = map("Zed", 1, "Bob", 1, "Amy", 1);
            assertEquals(map("Amy", 34, "Bob", 33, "Zed", 33), pool.distribute(100, in));
        }

        @Test
        void tieBrokenAlphabeticallyWithHashMapInput() {
            Map<String, Integer> in = new HashMap<>();
            in.put("Zara", 1);
            in.put("Mike", 1);
            in.put("Anna", 1);
            in.put("Dave", 1);
            // 2.5 each of 10? use 11: 2.75 each, floors 2*4=8, leftover 3 -> Anna, Dave, Mike
            Map<String, Integer> expected = map("Anna", 3, "Dave", 3, "Mike", 3, "Zara", 2);
            assertEquals(expected, pool.distribute(11, in));
        }

        @Test
        void multipleLeftoversGoToTopFractionsThenAlphabetical() {
            // total 6: A,B,C 16.667 each, D 50 -> 2 leftovers to A and B
            assertEquals(map("A", 17, "B", 17, "C", 16, "D", 50),
                    pool.distribute(100, map("A", 1, "B", 1, "C", 1, "D", 3)));
        }

        @Test
        void allFloorsZeroLeftoversAlphabetical() {
            // 0.667 each, 2 leftovers -> A and B
            assertEquals(map("A", 1, "B", 1, "C", 0), pool.distribute(2, map("C", 5, "B", 5, "A", 5)));
        }

        @Test
        void oneCentBetweenTwo() {
            assertEquals(map("A", 1, "B", 0), pool.distribute(1, map("B", 1, "A", 1)));
        }

        @Test
        void equalFractionsMustBeComparedExactly() {
            // total 6, pool 10: A 1.6667, Z 6.6667, M 1.6667 -> all fractions exactly 2/3.
            // floors 1 + 6 + 1 = 8, leftover 2 -> alphabetical: A, M.
            // (A floating-point comparison could wrongly rank Z first.)
            assertEquals(map("A", 2, "M", 2, "Z", 6), pool.distribute(10, map("Z", 4, "A", 1, "M", 1)));
        }

        @Test
        void tieBreakIsCaseSensitiveNaturalOrderForSimpleNames() {
            // names differing only after first letter
            assertEquals(map("Alex", 34, "Alice", 33, "Amir", 33),
                    pool.distribute(100, map("Amir", 2, "Alice", 2, "Alex", 2)));
        }
    }

    // ---------- R3: shares sum to pool ----------

    @Nested
    @DisplayName("R3 - shares always add up to poolCents")
    class SumsToPool {

        static Stream<Arguments> cases() {
            return Stream.of(
                    Arguments.of(100, map("A", 10, "B", 20)),
                    Arguments.of(1, map("A", 1, "B", 1, "C", 1)),
                    Arguments.of(999, map("A", 7, "B", 13, "C", 17, "D", 19)),
                    Arguments.of(12345, map("A", 480, "B", 375, "C", 0, "D", 222)),
                    Arguments.of(0, map("A", 3, "B", 4)),
                    Arguments.of(7, map("A", 1000, "B", 1, "C", 1)),
                    Arguments.of(Integer.MAX_VALUE, map("A", 1, "B", 2, "C", 3)));
        }

        @ParameterizedTest
        @MethodSource("cases")
        void sharesSumToPool(int poolCents, Map<String, Integer> minutes) {
            Map<String, Integer> result = pool.distribute(poolCents, minutes);
            long total = 0;
            for (int v : result.values()) {
                assertTrue(v >= 0, "share must not be negative");
                total += v;
            }
            assertEquals(poolCents, total);
        }

        @Test
        void sharesDifferFromExactByLessThanOneCent() {
            int poolCents = 9876;
            Map<String, Integer> minutes = map("A", 31, "B", 47, "C", 59, "D", 113);
            int totalMinutes = 31 + 47 + 59 + 113;
            Map<String, Integer> result = pool.distribute(poolCents, minutes);
            for (Map.Entry<String, Integer> e : minutes.entrySet()) {
                long floor = (long) poolCents * e.getValue() / totalMinutes;
                int share = result.get(e.getKey());
                assertTrue(share == floor || share == floor + 1,
                        e.getKey() + " got " + share + ", floor was " + floor);
            }
            assertEquals(poolCents, sum(result));
        }

        @Test
        void largeAmountsDoNotOverflow() {
            // 100,000,000 cents * 600 minutes overflows int
            // exact: A 66,666,666.67, B 33,333,333.33 -> leftover to A
            assertEquals(map("A", 66666667, "B", 33333333),
                    pool.distribute(100_000_000, map("A", 600, "B", 300)));
        }

        @Test
        void maxPoolSplitEvenly() {
            // Integer.MAX_VALUE is odd: 1073741823.5 each -> leftover to A
            assertEquals(map("A", 1073741824, "B", 1073741823),
                    pool.distribute(Integer.MAX_VALUE, map("B", 480, "A", 480)));
        }
    }

    // ---------- R4: every employee present ----------

    @Nested
    @DisplayName("R4 - result contains every employee")
    class AllEmployeesPresent {

        @Test
        void zeroMinuteEmployeeIncludedWithZero() {
            Map<String, Integer> result = pool.distribute(100, map("A", 0, "B", 10));
            assertEquals(map("A", 0, "B", 100), result);
            assertTrue(result.containsKey("A"));
        }

        @Test
        void zeroMinuteEmployeeNeverGetsLeftoverCent() {
            // B, C, D 0.667 each; A 0 -> leftovers go to B and C
            assertEquals(map("A", 0, "B", 1, "C", 1, "D", 0),
                    pool.distribute(2, map("A", 0, "B", 1, "C", 1, "D", 1)));
        }

        @Test
        void zeroMinuteEmployeeWithZeroPool() {
            assertEquals(map("A", 0, "B", 0), pool.distribute(0, map("A", 0, "B", 5)));
        }

        @Test
        void resultHasSameKeysAsInput() {
            Map<String, Integer> in = map("Ann", 120, "Ben", 0, "Cat", 75, "Dan", 300, "Eve", 1);
            Map<String, Integer> result = pool.distribute(5000, in);
            assertEquals(in.keySet(), result.keySet());
            assertEquals(5000, sum(result));
        }
    }

    // ---------- R5: validation ----------

    @Nested
    @DisplayName("R5 - invalid input throws IllegalArgumentException")
    class Validation {

        @ParameterizedTest
        @ValueSource(ints = {-1, -100, Integer.MIN_VALUE})
        void negativePool(int poolCents) {
            assertThrows(IllegalArgumentException.class,
                    () -> pool.distribute(poolCents, map("A", 10)));
        }

        @Test
        void nullMap() {
            assertThrows(IllegalArgumentException.class, () -> pool.distribute(100, null));
        }

        @Test
        void emptyMap() {
            assertThrows(IllegalArgumentException.class, () -> pool.distribute(100, new HashMap<>()));
        }

        @Test
        void negativeMinutes() {
            assertThrows(IllegalArgumentException.class,
                    () -> pool.distribute(100, map("A", 10, "B", -1)));
        }

        @Test
        void negativeMinutesEvenIfTotalPositive() {
            assertThrows(IllegalArgumentException.class,
                    () -> pool.distribute(100, map("A", 50, "B", -5, "C", 20)));
        }

        @Test
        void allZeroMinutes() {
            assertThrows(IllegalArgumentException.class,
                    () -> pool.distribute(100, map("A", 0, "B", 0)));
        }

        @Test
        void singleZeroMinuteEmployee() {
            assertThrows(IllegalArgumentException.class, () -> pool.distribute(0, map("A", 0)));
        }

        @Test
        void negativePoolWithNullMap() {
            assertThrows(IllegalArgumentException.class, () -> pool.distribute(-1, null));
        }
    }
}
```

Notes:
- `equalFractionsMustBeComparedExactly` checks that ties are found using exact (integer remainder) arithmetic. If an implementation subtracts `double` values, rounding error can make Z's fraction look slightly larger than A's and M's, which would wrongly break the alphabetical tie-break.
- `largeAmountsDoNotOverflow` and `maxPoolSplitEvenly` assume R1's formula holds for any valid `int` input. An implementation that multiplies `poolCents * minutes` in `int` will fail them.
- I didn't test a `null` minutes value or a `null` employee name, because the spec doesn't say what should happen.
