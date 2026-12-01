Here is a JUnit 5 test class for `TabSplitterImpl`. I worked out every expected value by hand from the specification only.

Checklist coverage:
- **Requirements:** R1 to R6 each have their own tests, and the requirement ID is in each method name.
- **Examples:** the spec example `split(1000, 3)` is asserted exactly as `[334, 333, 333]`.
- **Boundaries:**
  - `people` = 1 (valid), 0 (invalid), -1 (invalid).
  - `totalCents` = 0 (valid), -1 (invalid), 1 (valid).
  - Remainder = 0, remainder = 1, remainder = `people - 1`.
  - `totalCents` just below, equal to and just above `people`.
- **Invalid input:** every invalid case uses `assertThrows(IllegalArgumentException.class, ...)`. That includes `Integer.MIN_VALUE` and the case where both arguments are invalid.
- **Special values:**
  - Zero total, a single person and a large number of people.
  - `Integer.MAX_VALUE` as the total. The sum check uses `long`, so it cannot overflow.
- **Rounding:** the inputs are chosen so that integer division rounding down and leftover cents going to the front change the answer. For example, `[501, 500]` vs `[500, 501]`, and `[3, 3, 3, 2]`.
- **State:** the class has no stated state. I only check that repeated calls give the same result, and that a rejected call does not affect later calls.

```java
import static org.junit.jupiter.api.Assertions.assertArrayEquals;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;
import org.junit.jupiter.params.provider.ValueSource;

class TabSplitterTest {

    private TabSplitter splitter;

    @BeforeEach
    void setUp() {
        splitter = new TabSplitterImpl();
    }

    private static long sum(int[] shares) {
        long total = 0;
        for (int s : shares) {
            total += s;
        }
        return total;
    }

    // ---------------------------------------------------------------
    // R1: array length equals people
    // ---------------------------------------------------------------

    @Test
    void r1_lengthEqualsPeople_forThreePeople() {
        int[] result = splitter.split(1000, 3);
        assertNotNull(result);
        assertEquals(3, result.length);
    }

    @Test
    void r1_lengthEqualsPeople_forSinglePerson() {
        int[] result = splitter.split(500, 1);
        assertNotNull(result);
        assertEquals(1, result.length);
    }

    @Test
    void r1_lengthEqualsPeople_forManyPeople() {
        int[] result = splitter.split(12345, 1000);
        assertEquals(1000, result.length);
    }

    @ParameterizedTest
    @ValueSource(ints = {1, 2, 3, 7, 10, 100})
    void r1_lengthEqualsPeople_parameterized(int people) {
        assertEquals(people, splitter.split(999, people).length);
    }

    // ---------------------------------------------------------------
    // R2: shares add up exactly to totalCents
    // ---------------------------------------------------------------

    @ParameterizedTest
    @CsvSource({
        "1000, 3",
        "1, 3",
        "2, 5",
        "4, 5",
        "5, 5",
        "6, 5",
        "11, 4",
        "12, 4",
        "999, 7",
        "7, 1000",
        "0, 4"
    })
    void r2_sharesSumToTotal(int totalCents, int people) {
        assertEquals(totalCents, sum(splitter.split(totalCents, people)));
    }

    @Test
    void r2_sharesSumToTotal_forMaxIntTotal() {
        assertEquals(Integer.MAX_VALUE, sum(splitter.split(Integer.MAX_VALUE, 7)));
    }

    // ---------------------------------------------------------------
    // R3: integer division, leftover cents to first persons
    // ---------------------------------------------------------------

    @Test
    void r3_specExample_1000Split3() {
        assertArrayEquals(new int[] {334, 333, 333}, splitter.split(1000, 3));
    }

    @Test
    void r3_evenSplit_noRemainder() {
        assertArrayEquals(new int[] {3, 3, 3, 3}, splitter.split(12, 4));
    }

    @Test
    void r3_remainderOne_goesToIndexZero() {
        assertArrayEquals(new int[] {501, 500}, splitter.split(1001, 2));
    }

    @Test
    void r3_oddTotalTwoPeople_extraCentFirstNotLast() {
        assertArrayEquals(new int[] {500, 499}, splitter.split(999, 2));
    }

    @Test
    void r3_remainderPeopleMinusOne_allButLastGetExtra() {
        // 11 / 4 = 2, 11 % 4 = 3
        assertArrayEquals(new int[] {3, 3, 3, 2}, splitter.split(11, 4));
    }

    @Test
    void r3_singlePerson_getsWholeTotal() {
        assertArrayEquals(new int[] {10}, splitter.split(10, 1));
    }

    @Test
    void r3_oneCentThreePeople_firstGetsIt() {
        assertArrayEquals(new int[] {1, 0, 0}, splitter.split(1, 3));
    }

    @Test
    void r3_totalLessThanPeople_baseZeroLeftoverToFront() {
        assertArrayEquals(new int[] {1, 1, 0, 0, 0}, splitter.split(2, 5));
    }

    @Test
    void r3_totalOneBelowPeople_lastPersonGetsZero() {
        assertArrayEquals(new int[] {1, 1, 1, 1, 0}, splitter.split(4, 5));
    }

    @Test
    void r3_totalEqualsPeople_everyoneGetsOne() {
        assertArrayEquals(new int[] {1, 1, 1, 1, 1}, splitter.split(5, 5));
    }

    @Test
    void r3_totalOneAbovePeople_firstGetsTwo() {
        assertArrayEquals(new int[] {2, 1, 1, 1, 1}, splitter.split(6, 5));
    }

    @Test
    void r3_maxIntTotalSinglePerson() {
        assertArrayEquals(new int[] {Integer.MAX_VALUE}, splitter.split(Integer.MAX_VALUE, 1));
    }

    @Test
    void r3_maxIntTotalTwoPeople() {
        // 2147483647 / 2 = 1073741823, remainder 1
        assertArrayEquals(new int[] {1073741824, 1073741823}, splitter.split(Integer.MAX_VALUE, 2));
    }

    @Test
    void r3_maxIntTotalThreePeople() {
        // 2147483647 / 3 = 715827882, remainder 1
        assertArrayEquals(new int[] {715827883, 715827882, 715827882},
                splitter.split(Integer.MAX_VALUE, 3));
    }

    @Test
    void r3_manyPeople_firstSevenGetOneCentRestZero() {
        int[] result = splitter.split(7, 1000);
        for (int i = 0; i < 1000; i++) {
            assertEquals(i < 7 ? 1 : 0, result[i], "index " + i);
        }
    }

    @ParameterizedTest
    @CsvSource({
        "1000, 3",
        "999, 7",
        "12345, 100",
        "11, 4",
        "2, 5"
    })
    void r3_eachShareMatchesFormula(int totalCents, int people) {
        int[] result = splitter.split(totalCents, people);
        int base = totalCents / people;
        int leftover = totalCents % people;
        for (int i = 0; i < people; i++) {
            int expected = base + (i < leftover ? 1 : 0);
            assertEquals(expected, result[i], "index " + i);
        }
    }

    // ---------------------------------------------------------------
    // R4: zero total returns zeros
    // ---------------------------------------------------------------

    @Test
    void r4_zeroTotalSinglePerson() {
        assertArrayEquals(new int[] {0}, splitter.split(0, 1));
    }

    @Test
    void r4_zeroTotalFivePeople() {
        assertArrayEquals(new int[] {0, 0, 0, 0, 0}, splitter.split(0, 5));
    }

    @Test
    void r4_zeroTotalManyPeople() {
        int[] result = splitter.split(0, 1000);
        assertEquals(1000, result.length);
        for (int share : result) {
            assertEquals(0, share);
        }
    }

    // ---------------------------------------------------------------
    // R5: people < 1 throws IllegalArgumentException
    // ---------------------------------------------------------------

    @Test
    void r5_zeroPeopleThrows() {
        assertThrows(IllegalArgumentException.class, () -> splitter.split(1000, 0));
    }

    @Test
    void r5_negativeOnePeopleThrows() {
        assertThrows(IllegalArgumentException.class, () -> splitter.split(1000, -1));
    }

    @Test
    void r5_minIntPeopleThrows() {
        assertThrows(IllegalArgumentException.class, () -> splitter.split(1000, Integer.MIN_VALUE));
    }

    @Test
    void r5_zeroPeopleWithZeroTotalThrows() {
        assertThrows(IllegalArgumentException.class, () -> splitter.split(0, 0));
    }

    @Test
    void r5_onePersonIsValidBoundary() {
        assertArrayEquals(new int[] {1000}, splitter.split(1000, 1));
    }

    // ---------------------------------------------------------------
    // R6: negative totalCents throws IllegalArgumentException
    // ---------------------------------------------------------------

    @Test
    void r6_negativeOneTotalThrows() {
        assertThrows(IllegalArgumentException.class, () -> splitter.split(-1, 3));
    }

    @Test
    void r6_negativeTotalSinglePersonThrows() {
        assertThrows(IllegalArgumentException.class, () -> splitter.split(-1000, 1));
    }

    @Test
    void r6_minIntTotalThrows() {
        assertThrows(IllegalArgumentException.class, () -> splitter.split(Integer.MIN_VALUE, 2));
    }

    @Test
    void r5r6_bothArgumentsInvalidThrows() {
        assertThrows(IllegalArgumentException.class, () -> splitter.split(-1, 0));
    }

    @Test
    void r6_oneCentIsValidJustAboveZero() {
        assertArrayEquals(new int[] {1}, splitter.split(1, 1));
    }

    // ---------------------------------------------------------------
    // Sequences of calls (no state is specified)
    // ---------------------------------------------------------------

    @Test
    @DisplayName("Repeated calls on the same instance give the same result")
    void repeatedCallsGiveSameResult() {
        assertArrayEquals(new int[] {334, 333, 333}, splitter.split(1000, 3));
        assertArrayEquals(new int[] {334, 333, 333}, splitter.split(1000, 3));
    }

    @Test
    @DisplayName("Different calls on the same instance do not affect each other")
    void differentCallsAreIndependent() {
        assertArrayEquals(new int[] {3, 3, 3, 2}, splitter.split(11, 4));
        assertArrayEquals(new int[] {1, 0, 0}, splitter.split(1, 3));
        assertArrayEquals(new int[] {3, 3, 3, 2}, splitter.split(11, 4));
    }

    @Test
    @DisplayName("A rejected call does not affect later valid calls")
    void rejectedCallDoesNotAffectLaterCalls() {
        assertArrayEquals(new int[] {501, 500}, splitter.split(1001, 2));
        assertThrows(IllegalArgumentException.class, () -> splitter.split(1001, 0));
        assertArrayEquals(new int[] {501, 500}, splitter.split(1001, 2));
        assertThrows(IllegalArgumentException.class, () -> splitter.split(-5, 2));
        assertArrayEquals(new int[] {0, 0}, splitter.split(0, 2));
    }

    @Test
    void sharesAreNonIncreasingAndDifferByAtMostOne() {
        int[] result = splitter.split(12345, 100);
        for (int i = 1; i < result.length; i++) {
            assertTrue(result[i] <= result[i - 1], "non-increasing at " + i);
        }
        assertTrue(result[0] - result[result.length - 1] <= 1);
    }
}
```

Assumptions and notes:
- The spec does not say which error wins when both arguments are invalid. The test for that case only checks that an `IllegalArgumentException` is thrown.
- I did not test whether two calls return separate array objects, because the spec says nothing about it.
- The largest totals use `Integer.MAX_VALUE`. The tests sum the shares as `long`, so the check itself cannot overflow.
