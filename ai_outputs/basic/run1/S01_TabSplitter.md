```java
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;
import org.junit.jupiter.params.provider.ValueSource;

import java.util.Arrays;

import static org.junit.jupiter.api.Assertions.*;

class TabSplitterTest {

    private final TabSplitter splitter = new TabSplitterImpl();

    private static long sum(int[] a) {
        long s = 0;
        for (int v : a) s += v;
        return s;
    }

    private static int[] expected(int total, int people) {
        int[] r = new int[people];
        int base = total / people;
        int rem = total % people;
        for (int i = 0; i < people; i++) {
            r[i] = base + (i < rem ? 1 : 0);
        }
        return r;
    }

    // ---------- R3 example ----------

    @Test
    @DisplayName("R3: split(1000, 3) returns [334, 333, 333]")
    void specExample() {
        assertArrayEquals(new int[]{334, 333, 333}, splitter.split(1000, 3));
    }

    // ---------- R1 ----------

    @ParameterizedTest
    @ValueSource(ints = {1, 2, 3, 4, 5, 7, 10, 13, 100})
    @DisplayName("R1: result length equals people")
    void lengthEqualsPeople(int people) {
        int[] result = splitter.split(1234, people);
        assertNotNull(result);
        assertEquals(people, result.length);
    }

    @Test
    @DisplayName("R1: more people than cents still gives one slot per person")
    void morePeopleThanCents() {
        int[] result = splitter.split(2, 5);
        assertArrayEquals(new int[]{1, 1, 0, 0, 0}, result);
    }

    // ---------- R2 ----------

    @ParameterizedTest
    @CsvSource({
            "1000, 3",
            "1, 1",
            "1, 2",
            "99, 4",
            "100, 7",
            "12345, 11",
            "5, 10",
            "999999, 13",
            "2147483647, 2",
            "2147483647, 1000"
    })
    @DisplayName("R2: shares always sum exactly to total")
    void sharesSumToTotal(int total, int people) {
        int[] result = splitter.split(total, people);
        assertEquals(total, sum(result));
    }

    // ---------- R3 ----------

    @ParameterizedTest
    @CsvSource({
            "1000, 3",
            "1000, 1",
            "1000, 4",
            "1001, 4",
            "1002, 4",
            "1003, 4",
            "7, 3",
            "10, 6",
            "1, 3",
            "0, 3",
            "99, 100",
            "12345, 11",
            "2147483647, 2",
            "2147483647, 7"
    })
    @DisplayName("R3: base share plus one leftover cent for the first persons")
    void exactDistribution(int total, int people) {
        assertArrayEquals(expected(total, people), splitter.split(total, people));
    }

    @Test
    @DisplayName("R3: even split has no leftover")
    void evenSplit() {
        assertArrayEquals(new int[]{250, 250, 250, 250}, splitter.split(1000, 4));
    }

    @Test
    @DisplayName("R3: leftover goes to front, not the back")
    void leftoverGoesToFront() {
        assertArrayEquals(new int[]{4, 4, 3, 3}, splitter.split(14, 4));
    }

    @Test
    @DisplayName("R3: maximum leftover (people - 1)")
    void maximumLeftover() {
        assertArrayEquals(new int[]{2, 2, 2, 2, 1}, splitter.split(9, 5));
    }

    @Test
    @DisplayName("R3: single person gets the whole tab")
    void singlePerson() {
        assertArrayEquals(new int[]{4321}, splitter.split(4321, 1));
    }

    @Test
    @DisplayName("R3: one cent between several people")
    void oneCent() {
        assertArrayEquals(new int[]{1, 0, 0}, splitter.split(1, 3));
    }

    @Test
    @DisplayName("R3: shares are non-increasing and differ by at most one")
    void sharesDifferByAtMostOne() {
        int[] r = splitter.split(10007, 9);
        int min = Arrays.stream(r).min().getAsInt();
        int max = Arrays.stream(r).max().getAsInt();
        assertTrue(max - min <= 1);
        for (int i = 1; i < r.length; i++) {
            assertTrue(r[i - 1] >= r[i], "shares must be non-increasing");
        }
    }

    @Test
    @DisplayName("R3: Integer.MAX_VALUE total does not overflow")
    void maxValueTotal() {
        int[] r = splitter.split(Integer.MAX_VALUE, 2);
        assertArrayEquals(new int[]{1073741824, 1073741823}, r);
    }

    @Test
    @DisplayName("R3: large number of people")
    void manyPeople() {
        int people = 10_000;
        int total = 123_456;
        int[] r = splitter.split(total, people);
        assertArrayEquals(expected(total, people), r);
        assertEquals(total, sum(r));
    }

    @Test
    @DisplayName("Repeated calls are independent")
    void repeatedCallsIndependent() {
        int[] first = splitter.split(1000, 3);
        int[] second = splitter.split(10, 4);
        int[] third = splitter.split(1000, 3);
        assertArrayEquals(new int[]{334, 333, 333}, first);
        assertArrayEquals(new int[]{3, 3, 2, 2}, second);
        assertArrayEquals(new int[]{334, 333, 333}, third);
    }

    // ---------- R4 ----------

    @ParameterizedTest
    @ValueSource(ints = {1, 2, 5, 50})
    @DisplayName("R4: zero total returns all zeros")
    void zeroTotal(int people) {
        int[] r = splitter.split(0, people);
        assertEquals(people, r.length);
        for (int v : r) assertEquals(0, v);
    }

    // ---------- R5 ----------

    @ParameterizedTest
    @ValueSource(ints = {0, -1, -5, Integer.MIN_VALUE})
    @DisplayName("R5: people < 1 throws IllegalArgumentException")
    void invalidPeople(int people) {
        assertThrows(IllegalArgumentException.class, () -> splitter.split(1000, people));
    }

    @Test
    @DisplayName("R5: zero people with zero total still throws")
    void zeroPeopleZeroTotal() {
        assertThrows(IllegalArgumentException.class, () -> splitter.split(0, 0));
    }

    // ---------- R6 ----------

    @ParameterizedTest
    @ValueSource(ints = {-1, -100, -1000, Integer.MIN_VALUE})
    @DisplayName("R6: negative total throws IllegalArgumentException")
    void negativeTotal(int total) {
        assertThrows(IllegalArgumentException.class, () -> splitter.split(total, 3));
    }

    @Test
    @DisplayName("R6: negative total with one person throws")
    void negativeTotalOnePerson() {
        assertThrows(IllegalArgumentException.class, () -> splitter.split(-1, 1));
    }

    @Test
    @DisplayName("R5/R6: both invalid throws IllegalArgumentException")
    void bothInvalid() {
        assertThrows(IllegalArgumentException.class, () -> splitter.split(-10, 0));
    }
}
```
