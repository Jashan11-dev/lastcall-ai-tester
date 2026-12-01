Here is a JUnit 5 test class for `TabSplitterImpl`. It covers every requirement (R1–R6), the example from the spec, and some edge cases: one person, more people than cents, an exact split, large totals, and the boundary values for invalid input.

```java
import static org.junit.jupiter.api.Assertions.*;

import java.util.stream.Stream;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Nested;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.Arguments;
import org.junit.jupiter.params.provider.CsvSource;
import org.junit.jupiter.params.provider.MethodSource;
import org.junit.jupiter.params.provider.ValueSource;

class TabSplitterTest {

    private TabSplitter splitter;

    @BeforeEach
    void setUp() {
        splitter = new TabSplitterImpl();
    }

    // ---------- helpers ----------

    private static long sum(int[] shares) {
        long s = 0;
        for (int v : shares) {
            s += v;
        }
        return s;
    }

    /** Builds the expected array according to R3. */
    private static int[] expected(int total, int people) {
        int[] result = new int[people];
        int base = total / people;
        int rem = total % people;
        for (int i = 0; i < people; i++) {
            result[i] = base + (i < rem ? 1 : 0);
        }
        return result;
    }

    // ---------- R1: array length ----------

    @Nested
    @DisplayName("R1 - array length equals people")
    class Length {

        @ParameterizedTest
        @CsvSource({
            "1000, 1",
            "1000, 3",
            "1000, 7",
            "0, 5",
            "1, 10",
            "999, 1000"
        })
        void lengthEqualsPeople(int total, int people) {
            int[] shares = splitter.split(total, people);
            assertNotNull(shares);
            assertEquals(people, shares.length);
        }

        @Test
        void largeNumberOfPeople() {
            int people = 100_000;
            int[] shares = splitter.split(12_345, people);
            assertEquals(people, shares.length);
            assertEquals(12_345L, sum(shares));
        }
    }

    // ---------- R2: sum ----------

    @Nested
    @DisplayName("R2 - shares add up to total")
    class Sum {

        @ParameterizedTest
        @CsvSource({
            "1000, 3",
            "1001, 3",
            "1002, 3",
            "1, 1",
            "1, 2",
            "7, 3",
            "100, 7",
            "99999, 13",
            "5, 10",
            "0, 4"
        })
        void sharesSumToTotal(int total, int people) {
            assertEquals(total, sum(splitter.split(total, people)));
        }

        @Test
        void maxIntTotalSumsCorrectly() {
            int[] shares = splitter.split(Integer.MAX_VALUE, 3);
            assertEquals(Integer.MAX_VALUE, sum(shares));
        }

        @Test
        void maxIntTotalSinglePerson() {
            assertArrayEquals(new int[] {Integer.MAX_VALUE},
                    splitter.split(Integer.MAX_VALUE, 1));
        }

        @Test
        void maxIntPeople() {
            // Avoid allocating huge arrays: use a modest people count with a big total.
            int[] shares = splitter.split(Integer.MAX_VALUE, 1000);
            assertEquals(1000, shares.length);
            assertEquals(Integer.MAX_VALUE, sum(shares));
        }
    }

    // ---------- R3: distribution ----------

    @Nested
    @DisplayName("R3 - base share plus leftover cents to first persons")
    class Distribution {

        @Test
        void specExample() {
            assertArrayEquals(new int[] {334, 333, 333}, splitter.split(1000, 3));
        }

        @Test
        void evenSplitHasNoLeftover() {
            assertArrayEquals(new int[] {250, 250, 250, 250}, splitter.split(1000, 4));
        }

        @Test
        void twoLeftoverCentsGoToFirstTwo() {
            assertArrayEquals(new int[] {334, 334, 333}, splitter.split(1001, 3));
        }

        @Test
        void leftoverEqualsPeopleMinusOne() {
            // 13 / 4 = 3 remainder 3
            assertArrayEquals(new int[] {4, 4, 4, 3}, splitter.split(13, 4));
        }

        @Test
        void singlePersonGetsEverything() {
            assertArrayEquals(new int[] {1234}, splitter.split(1234, 1));
        }

        @Test
        void fewerCentsThanPeople() {
            assertArrayEquals(new int[] {1, 1, 1, 0, 0}, splitter.split(3, 5));
        }

        @Test
        void oneCentManyPeople() {
            assertArrayEquals(new int[] {1, 0, 0, 0}, splitter.split(1, 4));
        }

        @Test
        void totalEqualsPeople() {
            assertArrayEquals(new int[] {1, 1, 1, 1, 1, 1}, splitter.split(6, 6));
        }

        @Test
        void totalOneLessThanPeople() {
            assertArrayEquals(new int[] {1, 1, 1, 1, 0}, splitter.split(4, 5));
        }

        @Test
        void maxIntSplitThreeWays() {
            // 2147483647 = 3 * 715827882 + 1
            assertArrayEquals(new int[] {715827883, 715827882, 715827882},
                    splitter.split(Integer.MAX_VALUE, 3));
        }

        @Test
        void sharesAreNonIncreasingAndDifferByAtMostOne() {
            int[] shares = splitter.split(10_007, 9);
            int min = Integer.MAX_VALUE;
            int max = Integer.MIN_VALUE;
            for (int i = 0; i < shares.length; i++) {
                min = Math.min(min, shares[i]);
                max = Math.max(max, shares[i]);
                if (i > 0) {
                    assertTrue(shares[i - 1] >= shares[i],
                            "shares must be non-increasing at index " + i);
                }
            }
            assertTrue(max - min <= 1);
        }

        static Stream<Arguments> cases() {
            return Stream.of(
                Arguments.of(1000, 3),
                Arguments.of(1000, 6),
                Arguments.of(1000, 7),
                Arguments.of(1, 1),
                Arguments.of(2, 3),
                Arguments.of(100, 1),
                Arguments.of(100, 99),
                Arguments.of(100, 101),
                Arguments.of(12_345, 17),
                Arguments.of(987_654_321, 11),
                Arguments.of(Integer.MAX_VALUE, 2),
                Arguments.of(Integer.MAX_VALUE, 7),
                Arguments.of(Integer.MAX_VALUE - 1, 10)
            );
        }

        @ParameterizedTest(name = "split({0}, {1})")
        @MethodSource("cases")
        void matchesExpectedDistribution(int total, int people) {
            assertArrayEquals(expected(total, people), splitter.split(total, people));
        }
    }

    // ---------- R4: zero total ----------

    @Nested
    @DisplayName("R4 - zero total returns zeros")
    class ZeroTotal {

        @ParameterizedTest
        @ValueSource(ints = {1, 2, 3, 10, 1000})
        void zeroTotalReturnsAllZeros(int people) {
            int[] shares = splitter.split(0, people);
            assertEquals(people, shares.length);
            assertArrayEquals(new int[people], shares);
        }
    }

    // ---------- R5: invalid people ----------

    @Nested
    @DisplayName("R5 - people < 1 throws")
    class InvalidPeople {

        @ParameterizedTest
        @ValueSource(ints = {0, -1, -2, -100, Integer.MIN_VALUE})
        void peopleLessThanOneThrows(int people) {
            assertThrows(IllegalArgumentException.class,
                    () -> splitter.split(1000, people));
        }

        @Test
        void zeroPeopleWithZeroTotalThrows() {
            assertThrows(IllegalArgumentException.class,
                    () -> splitter.split(0, 0));
        }

        @Test
        void onePersonIsValid() {
            assertDoesNotThrow(() -> splitter.split(1000, 1));
        }
    }

    // ---------- R6: negative total ----------

    @Nested
    @DisplayName("R6 - negative total throws")
    class NegativeTotal {

        @ParameterizedTest
        @ValueSource(ints = {-1, -2, -1000, Integer.MIN_VALUE})
        void negativeTotalThrows(int total) {
            assertThrows(IllegalArgumentException.class,
                    () -> splitter.split(total, 3));
        }

        @Test
        void negativeTotalSinglePersonThrows() {
            assertThrows(IllegalArgumentException.class,
                    () -> splitter.split(-1, 1));
        }

        @Test
        void bothArgumentsInvalidThrows() {
            assertThrows(IllegalArgumentException.class,
                    () -> splitter.split(-5, 0));
        }

        @Test
        void zeroTotalIsValid() {
            assertDoesNotThrow(() -> splitter.split(0, 3));
        }
    }

    // ---------- misc ----------

    @Test
    void repeatedCallsReturnIndependentArrays() {
        int[] first = splitter.split(1000, 3);
        first[0] = -999;
        int[] second = splitter.split(1000, 3);
        assertArrayEquals(new int[] {334, 333, 333}, second);
    }

    @Test
    void implementsInterface() {
        assertTrue(new TabSplitterImpl() instanceof TabSplitter);
    }
}
```

A few notes:

- `expected(total, people)` restates R3 inside the test so the parameterized cases can check exact values, not just the sum and length.
- The `Integer.MAX_VALUE` tests catch implementations that overflow, for example by computing `base * people` or adding up an `int` sum the wrong way.
- The test with both arguments invalid (`split(-5, 0)`) checks only that an `IllegalArgumentException` is thrown. The spec doesn't say which check runs first, so the test doesn't check the message or the order.
