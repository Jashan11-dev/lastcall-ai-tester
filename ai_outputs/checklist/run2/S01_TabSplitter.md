Here is a JUnit 5 test class for `TabSplitterImpl`. I worked out every expected value by hand from the specification.

Checklist coverage:
- **Requirements:** Each of R1 to R6 has its own tests, and the requirement ID is in the method name.
- **Examples:** `split(1000, 3)` is checked exactly against `[334, 333, 333]`.
- **Boundaries:**
  - `people`: 0 and -1 (invalid), 1 (valid), plus `Integer.MIN_VALUE`.
  - `totalCents`: -1 (invalid), 0, 1 and `Integer.MAX_VALUE`.
  - Leftover: 0, 1, and the largest possible value (`people - 1`).
- **Invalid input:** `assertThrows(IllegalArgumentException.class, ...)` for both R5 and R6, and for the case where both arguments are invalid.
- **Special values:**
  - Zero total, with one person and with many.
  - A single person.
  - A total smaller than the number of people.
  - Maximum `int` totals. Sums are added up in `long` so the check itself can't overflow.
- **Rounding:**
  - Odd totals split between 2 people (the "exact half" case), where the extra cent must go to index 0.
  - Totals one cent above and one cent below an even multiple.
- **State and sequences:** The class has no stated state, so I only checked that repeated calls on one instance return the same result, and that a call still works normally after a rejected one.

```java
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;
import org.junit.jupiter.params.provider.ValueSource;

import static org.junit.jupiter.api.Assertions.*;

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
    @DisplayName("R1: one person yields array of length 1")
    void r1_lengthEqualsPeople_singlePerson() {
        assertEquals(1, splitter.split(500, 1).length);
    }

    @Test
    @DisplayName("R1: three people yields array of length 3")
    void r1_lengthEqualsPeople_threePeople() {
        assertEquals(3, splitter.split(1000, 3).length);
    }

    @Test
    @DisplayName("R1: more people than cents still yields array of length people")
    void r1_lengthEqualsPeople_morePeopleThanCents() {
        assertEquals(7, splitter.split(3, 7).length);
    }

    @ParameterizedTest(name = "R1: split({0}, {1}) has length {1}")
    @CsvSource({
            "0, 1",
            "0, 5",
            "1, 2",
            "100, 10",
            "1001, 4",
            "12345, 13"
    })
    void r1_lengthEqualsPeople_parameterized(int total, int people) {
        assertEquals(people, splitter.split(total, people).length);
    }

    // ---------------------------------------------------------------
    // R2: shares always sum exactly to totalCents
    // ---------------------------------------------------------------

    @ParameterizedTest(name = "R2: split({0}, {1}) sums to {0}")
    @CsvSource({
            "0, 1",
            "0, 4",
            "1, 1",
            "1, 3",
            "2, 3",
            "999, 3",
            "1000, 3",
            "1001, 3",
            "1002, 3",
            "7, 2",
            "100, 7",
            "12345, 13",
            "3, 7"
    })
    void r2_sharesSumToTotal(int total, int people) {
        assertEquals(total, sum(splitter.split(total, people)));
    }

    @Test
    @DisplayName("R2: maximum int total split among several people sums exactly")
    void r2_sharesSumToTotal_maxIntTotal() {
        int[] result = splitter.split(Integer.MAX_VALUE, 7);
        assertEquals((long) Integer.MAX_VALUE, sum(result));
    }

    // ---------------------------------------------------------------
    // R3: base share + leftover cents to the first persons
    // ---------------------------------------------------------------

    @Test
    @DisplayName("R3 example: split(1000, 3) returns [334, 333, 333]")
    void r3_specExample_1000_3() {
        assertArrayEquals(new int[]{334, 333, 333}, splitter.split(1000, 3));
    }

    @Test
    @DisplayName("R3: no leftover (999 / 3) gives equal shares")
    void r3_noLeftover_equalShares() {
        assertArrayEquals(new int[]{333, 333, 333}, splitter.split(999, 3));
    }

    @Test
    @DisplayName("R3: leftover of 2 (1001 / 3) goes to index 0 and 1")
    void r3_leftoverTwo_goesToFirstTwo() {
        assertArrayEquals(new int[]{334, 334, 333}, splitter.split(1001, 3));
    }

    @Test
    @DisplayName("R3: leftover wraps to zero again at next multiple (1002 / 3)")
    void r3_nextMultiple_equalShares() {
        assertArrayEquals(new int[]{334, 334, 334}, splitter.split(1002, 3));
    }

    @Test
    @DisplayName("R3: leftover equal to people - 1 (maximum leftover)")
    void r3_maximumLeftover() {
        // 104 / 5 = 20 remainder 4
        assertArrayEquals(new int[]{21, 21, 21, 21, 20}, splitter.split(104, 5));
    }

    @Test
    @DisplayName("R3: leftover of exactly 1 goes only to index 0")
    void r3_leftoverOne_goesToIndexZeroOnly() {
        // 101 / 5 = 20 remainder 1
        assertArrayEquals(new int[]{21, 20, 20, 20, 20}, splitter.split(101, 5));
    }

    @Test
    @DisplayName("R3: single person receives the whole total")
    void r3_singlePerson_getsEverything() {
        assertArrayEquals(new int[]{1234}, splitter.split(1234, 1));
    }

    @Test
    @DisplayName("R3: 1 cent among 3 people goes to index 0")
    void r3_oneCentThreePeople() {
        assertArrayEquals(new int[]{1, 0, 0}, splitter.split(1, 3));
    }

    @Test
    @DisplayName("R3: 2 cents among 3 people go to index 0 and 1")
    void r3_twoCentsThreePeople() {
        assertArrayEquals(new int[]{1, 1, 0}, splitter.split(2, 3));
    }

    @Test
    @DisplayName("R3: total smaller than people (3 cents, 7 people)")
    void r3_totalLessThanPeople() {
        assertArrayEquals(new int[]{1, 1, 1, 0, 0, 0, 0}, splitter.split(3, 7));
    }

    @Test
    @DisplayName("R3: total equal to people gives one cent each")
    void r3_totalEqualsPeople() {
        assertArrayEquals(new int[]{1, 1, 1, 1}, splitter.split(4, 4));
    }

    @Test
    @DisplayName("R3: total one below people (people - 1 cents)")
    void r3_totalOneBelowPeople() {
        assertArrayEquals(new int[]{1, 1, 1, 0}, splitter.split(3, 4));
    }

    @Test
    @DisplayName("R3: total one above people")
    void r3_totalOneAbovePeople() {
        assertArrayEquals(new int[]{2, 1, 1, 1}, splitter.split(5, 4));
    }

    // Rounding-direction cases: exact halves must give the extra cent to index 0.

    @Test
    @DisplayName("R3 half case: 1 cent between 2 people gives [1, 0]")
    void r3_halfCase_oneCentTwoPeople() {
        assertArrayEquals(new int[]{1, 0}, splitter.split(1, 2));
    }

    @Test
    @DisplayName("R3 half case: 3 cents between 2 people gives [2, 1]")
    void r3_halfCase_threeCentsTwoPeople() {
        assertArrayEquals(new int[]{2, 1}, splitter.split(3, 2));
    }

    @Test
    @DisplayName("R3 half case: 1001 cents between 2 people gives [501, 500]")
    void r3_halfCase_1001TwoPeople() {
        assertArrayEquals(new int[]{501, 500}, splitter.split(1001, 2));
    }

    @Test
    @DisplayName("R3: even total between 2 people gives equal halves")
    void r3_evenTotalTwoPeople() {
        assertArrayEquals(new int[]{500, 500}, splitter.split(1000, 2));
    }

    @Test
    @DisplayName("R3: one cent below even multiple (999 / 2)")
    void r3_oneBelowEvenMultipleTwoPeople() {
        assertArrayEquals(new int[]{500, 499}, splitter.split(999, 2));
    }

    @Test
    @DisplayName("R3: integer division truncates, not rounds (2/3 of a cent each is not rounded up)")
    void r3_truncatesRatherThanRounds() {
        // 8 / 3 = 2 remainder 2 -> [3, 3, 2] (not [3, 3, 3] or [2, 3, 3])
        assertArrayEquals(new int[]{3, 3, 2}, splitter.split(8, 3));
    }

    @Test
    @DisplayName("R3: larger example 12345 / 13")
    void r3_largerExample() {
        // 12345 / 13 = 949 remainder 8
        int[] expected = {950, 950, 950, 950, 950, 950, 950, 950, 949, 949, 949, 949, 949};
        assertArrayEquals(expected, splitter.split(12345, 13));
    }

    @Test
    @DisplayName("R3: maximum int total with one person")
    void r3_maxIntSinglePerson() {
        assertArrayEquals(new int[]{Integer.MAX_VALUE}, splitter.split(Integer.MAX_VALUE, 1));
    }

    @Test
    @DisplayName("R3: maximum int total with two people")
    void r3_maxIntTwoPeople() {
        // 2147483647 / 2 = 1073741823 remainder 1
        assertArrayEquals(new int[]{1073741824, 1073741823},
                splitter.split(Integer.MAX_VALUE, 2));
    }

    @Test
    @DisplayName("R3: maximum int total with seven people")
    void r3_maxIntSevenPeople() {
        // 2147483647 / 7 = 306783378 remainder 1
        int b = 306783378;
        assertArrayEquals(new int[]{b + 1, b, b, b, b, b, b},
                splitter.split(Integer.MAX_VALUE, 7));
    }

    @ParameterizedTest(name = "R3: split({0}, {1}) matches base/leftover rule")
    @CsvSource({
            "1, 1",
            "10, 3",
            "11, 3",
            "100, 7",
            "101, 6",
            "5, 10",
            "9999, 10",
            "123456, 17"
    })
    void r3_eachShareMatchesRule(int total, int people) {
        int[] result = splitter.split(total, people);
        int base = total / people;
        int leftover = total % people;
        for (int i = 0; i < people; i++) {
            int expected = (i < leftover) ? base + 1 : base;
            assertEquals(expected, result[i], "share at index " + i);
        }
    }

    // ---------------------------------------------------------------
    // R4: zero total returns array of zeros
    // ---------------------------------------------------------------

    @Test
    @DisplayName("R4: zero total with one person returns [0]")
    void r4_zeroTotal_onePerson() {
        assertArrayEquals(new int[]{0}, splitter.split(0, 1));
    }

    @Test
    @DisplayName("R4: zero total with four people returns [0, 0, 0, 0]")
    void r4_zeroTotal_fourPeople() {
        assertArrayEquals(new int[]{0, 0, 0, 0}, splitter.split(0, 4));
    }

    @Test
    @DisplayName("R4: zero total does not throw")
    void r4_zeroTotal_doesNotThrow() {
        assertDoesNotThrow(() -> splitter.split(0, 3));
    }

    // ---------------------------------------------------------------
    // R5: people < 1 throws IllegalArgumentException
    // ---------------------------------------------------------------

    @Test
    @DisplayName("R5: zero people throws IllegalArgumentException")
    void r5_zeroPeople_throws() {
        assertThrows(IllegalArgumentException.class, () -> splitter.split(1000, 0));
    }

    @Test
    @DisplayName("R5: negative people (-1) throws IllegalArgumentException")
    void r5_negativePeople_throws() {
        assertThrows(IllegalArgumentException.class, () -> splitter.split(1000, -1));
    }

    @Test
    @DisplayName("R5: Integer.MIN_VALUE people throws IllegalArgumentException")
    void r5_minIntPeople_throws() {
        assertThrows(IllegalArgumentException.class, () -> splitter.split(1000, Integer.MIN_VALUE));
    }

    @Test
    @DisplayName("R5: zero people with zero total still throws IllegalArgumentException")
    void r5_zeroPeopleZeroTotal_throws() {
        assertThrows(IllegalArgumentException.class, () -> splitter.split(0, 0));
    }

    @Test
    @DisplayName("R5 boundary: one person is valid (just inside)")
    void r5_onePerson_isValid() {
        assertDoesNotThrow(() -> splitter.split(1000, 1));
    }

    @ParameterizedTest(name = "R5: people = {0} throws")
    @ValueSource(ints = {0, -1, -2, -100})
    void r5_invalidPeople_parameterized(int people) {
        assertThrows(IllegalArgumentException.class, () -> splitter.split(500, people));
    }

    // ---------------------------------------------------------------
    // R6: negative totalCents throws IllegalArgumentException
    // ---------------------------------------------------------------

    @Test
    @DisplayName("R6: total of -1 throws IllegalArgumentException")
    void r6_negativeOneTotal_throws() {
        assertThrows(IllegalArgumentException.class, () -> splitter.split(-1, 3));
    }

    @Test
    @DisplayName("R6: large negative total throws IllegalArgumentException")
    void r6_largeNegativeTotal_throws() {
        assertThrows(IllegalArgumentException.class, () -> splitter.split(-1000, 3));
    }

    @Test
    @DisplayName("R6: Integer.MIN_VALUE total throws IllegalArgumentException")
    void r6_minIntTotal_throws() {
        assertThrows(IllegalArgumentException.class, () -> splitter.split(Integer.MIN_VALUE, 2));
    }

    @Test
    @DisplayName("R6: negative total with one person throws IllegalArgumentException")
    void r6_negativeTotalOnePerson_throws() {
        assertThrows(IllegalArgumentException.class, () -> splitter.split(-5, 1));
    }

    @Test
    @DisplayName("R6 boundary: total of 1 is valid (just inside, above zero)")
    void r6_oneCentTotal_isValid() {
        assertArrayEquals(new int[]{1}, splitter.split(1, 1));
    }

    @Test
    @DisplayName("R5 + R6: both arguments invalid throws IllegalArgumentException")
    void r5r6_bothInvalid_throws() {
        assertThrows(IllegalArgumentException.class, () -> splitter.split(-1, 0));
    }

    // ---------------------------------------------------------------
    // Sequences on a single instance
    // ---------------------------------------------------------------

    @Test
    @DisplayName("Sequence: repeated identical calls on same instance give identical results")
    void sequence_repeatedCallsConsistent() {
        assertArrayEquals(new int[]{334, 333, 333}, splitter.split(1000, 3));
        assertArrayEquals(new int[]{334, 333, 333}, splitter.split(1000, 3));
    }

    @Test
    @DisplayName("Sequence: different calls on same instance do not affect each other")
    void sequence_differentCallsIndependent() {
        assertArrayEquals(new int[]{334, 333, 333}, splitter.split(1000, 3));
        assertArrayEquals(new int[]{2, 1}, splitter.split(3, 2));
        assertArrayEquals(new int[]{0, 0, 0, 0}, splitter.split(0, 4));
        assertArrayEquals(new int[]{334, 333, 333}, splitter.split(1000, 3));
    }

    @Test
    @DisplayName("Sequence: valid call after rejected people value still works correctly")
    void sequence_validCallAfterRejectedPeople() {
        assertThrows(IllegalArgumentException.class, () -> splitter.split(1000, 0));
        assertArrayEquals(new int[]{334, 333, 333}, splitter.split(1000, 3));
    }

    @Test
    @DisplayName("Sequence: valid call after rejected negative total still works correctly")
    void sequence_validCallAfterRejectedTotal() {
        assertThrows(IllegalArgumentException.class, () -> splitter.split(-1, 3));
        assertArrayEquals(new int[]{1, 1, 0}, splitter.split(2, 3));
    }

    @Test
    @DisplayName("Sequence: modifying a returned array does not affect later results")
    void sequence_mutatingResultDoesNotAffectLaterCalls() {
        int[] first = splitter.split(1000, 3);
        first[0] = -999;
        assertArrayEquals(new int[]{334, 333, 333}, splitter.split(1000, 3));
    }
}
```
