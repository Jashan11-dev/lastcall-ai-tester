Below is a JUnit 5 test class for `ChipColorUpImpl`. I worked out every expected value by hand from the specification. Here is how it maps to the checklist:

- **Requirements:** every test name includes its requirement ID (R1 to R5).
- **Example:** 137 gives {100:1, 25:1, 5:2, 1:2}, checked exactly.
- **Boundaries:** each chip value is tested exactly, one below and one above (4/5/6, 24/25/26, 99/100/101), plus 0, -1 and `Integer.MIN_VALUE`.
- **Invalid input:** negative amounts must throw `IllegalArgumentException`, checked with `assertThrows`.
- **Special values:** 0 (R4), 1, and `Integer.MAX_VALUE` (2147483647 = 21474836×100 + 1×25 + 4×5 + 2×1).
- **Key set and order:** R2 checks the exact key set, including zero counts. R3 checks the order in which keys come back, for several amounts.
- **Consistency:** a parameterized test checks that the chip total adds up to the amount and that each lower chip's count stays below what would combine into the next chip (greedy minimality).
- **Not applicable:** the specification has no rounding and no state, so those checklist items don't apply. Each call is independent, and one test checks that repeated calls give the same result.

```java
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;
import org.junit.jupiter.params.provider.ValueSource;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;

import static org.junit.jupiter.api.Assertions.*;

class ChipColorUpTest {

    private static final List<Integer> DESCENDING_KEYS = Arrays.asList(100, 25, 5, 1);

    private Map<Integer, Integer> colorUp(int amount) {
        return new ChipColorUpImpl().colorUp(amount);
    }

    private static void assertChips(Map<Integer, Integer> result, int c100, int c25, int c5, int c1) {
        assertNotNull(result, "result map must not be null");
        assertEquals(4, result.size(), "map must contain exactly four keys");
        assertEquals(Integer.valueOf(c100), result.get(100), "count of $100 chips");
        assertEquals(Integer.valueOf(c25), result.get(25), "count of $25 chips");
        assertEquals(Integer.valueOf(c5), result.get(5), "count of $5 chips");
        assertEquals(Integer.valueOf(c1), result.get(1), "count of $1 chips");
    }

    // ---------------------------------------------------------------
    // R1 - fewest chips, greedy from largest denomination
    // ---------------------------------------------------------------

    @Test
    @DisplayName("R1: specification example 137 -> {100:1, 25:1, 5:2, 1:2}")
    void r1_specExample137() {
        assertChips(colorUp(137), 1, 1, 2, 2);
    }

    @Test
    @DisplayName("R1: 1 dollar -> one $1 chip")
    void r1_oneDollar() {
        assertChips(colorUp(1), 0, 0, 0, 1);
    }

    @Test
    @DisplayName("R1: 4 dollars (just below $5) -> four $1 chips")
    void r1_justBelowFive() {
        assertChips(colorUp(4), 0, 0, 0, 4);
    }

    @Test
    @DisplayName("R1: 5 dollars (exactly $5) -> one $5 chip")
    void r1_exactlyFive() {
        assertChips(colorUp(5), 0, 0, 1, 0);
    }

    @Test
    @DisplayName("R1: 6 dollars (just above $5) -> one $5 and one $1")
    void r1_justAboveFive() {
        assertChips(colorUp(6), 0, 0, 1, 1);
    }

    @Test
    @DisplayName("R1: 24 dollars (just below $25) -> four $5 and four $1")
    void r1_justBelowTwentyFive() {
        assertChips(colorUp(24), 0, 0, 4, 4);
    }

    @Test
    @DisplayName("R1: 25 dollars (exactly $25) -> one $25 chip")
    void r1_exactlyTwentyFive() {
        assertChips(colorUp(25), 0, 1, 0, 0);
    }

    @Test
    @DisplayName("R1: 26 dollars (just above $25) -> one $25 and one $1")
    void r1_justAboveTwentyFive() {
        assertChips(colorUp(26), 0, 1, 0, 1);
    }

    @Test
    @DisplayName("R1: 30 dollars -> one $25 and one $5")
    void r1_thirty() {
        assertChips(colorUp(30), 0, 1, 1, 0);
    }

    @Test
    @DisplayName("R1: 75 dollars -> three $25 chips")
    void r1_seventyFive() {
        assertChips(colorUp(75), 0, 3, 0, 0);
    }

    @Test
    @DisplayName("R1: 99 dollars (just below $100) -> three $25, four $5, four $1")
    void r1_justBelowHundred() {
        assertChips(colorUp(99), 0, 3, 4, 4);
    }

    @Test
    @DisplayName("R1: 100 dollars (exactly $100) -> one $100 chip")
    void r1_exactlyHundred() {
        assertChips(colorUp(100), 1, 0, 0, 0);
    }

    @Test
    @DisplayName("R1: 101 dollars (just above $100) -> one $100 and one $1")
    void r1_justAboveHundred() {
        assertChips(colorUp(101), 1, 0, 0, 1);
    }

    @Test
    @DisplayName("R1: 199 dollars -> one $100, three $25, four $5, four $1")
    void r1_oneNinetyNine() {
        assertChips(colorUp(199), 1, 3, 4, 4);
    }

    @Test
    @DisplayName("R1: 200 dollars -> two $100 chips")
    void r1_twoHundred() {
        assertChips(colorUp(200), 2, 0, 0, 0);
    }

    @Test
    @DisplayName("R1: 1000 dollars -> ten $100 chips")
    void r1_oneThousand() {
        assertChips(colorUp(1000), 10, 0, 0, 0);
    }

    @Test
    @DisplayName("R1: 1234 dollars -> 12x$100, 1x$25, 1x$5, 4x$1")
    void r1_largerMixedAmount() {
        assertChips(colorUp(1234), 12, 1, 1, 4);
    }

    @Test
    @DisplayName("R1: Integer.MAX_VALUE -> 21474836x$100, 1x$25, 4x$5, 2x$1")
    void r1_maximumIntAmount() {
        assertChips(colorUp(Integer.MAX_VALUE), 21474836, 1, 4, 2);
    }

    @ParameterizedTest(name = "R1: {0} dollars -> chip values sum back to the amount and greedy limits hold")
    @ValueSource(ints = {1, 2, 3, 4, 5, 6, 9, 10, 19, 20, 24, 25, 26, 49, 50, 74, 99, 100, 101, 137, 149, 999, 12345})
    void r1_totalsMatchAmountAndGreedyLimitsHold(int amount) {
        Map<Integer, Integer> result = colorUp(amount);
        long total = 100L * result.get(100) + 25L * result.get(25) + 5L * result.get(5) + result.get(1);
        assertEquals(amount, total, "chip values must sum to the amount");
        assertTrue(result.get(25) < 4, "fewer than four $25 chips (four would be a $100)");
        assertTrue(result.get(5) < 5, "fewer than five $5 chips (five would be a $25)");
        assertTrue(result.get(1) < 5, "fewer than five $1 chips (five would be a $5)");
        assertTrue(result.get(100) >= 0 && result.get(25) >= 0 && result.get(5) >= 0 && result.get(1) >= 0,
                "counts are non-negative");
    }

    @ParameterizedTest(name = "R1: {0} -> {1}x100, {2}x25, {3}x5, {4}x1")
    @CsvSource({
            "2,   0, 0, 0, 2",
            "10,  0, 0, 2, 0",
            "29,  0, 1, 0, 4",
            "50,  0, 2, 0, 0",
            "124, 1, 0, 4, 4",
            "125, 1, 1, 0, 0",
            "126, 1, 1, 0, 1",
            "355, 3, 2, 1, 0"
    })
    void r1_parameterizedExactBreakdowns(int amount, int c100, int c25, int c5, int c1) {
        assertChips(colorUp(amount), c100, c25, c5, c1);
    }

    @Test
    @DisplayName("R1: repeated calls on the same instance give independent, identical results")
    void r1_repeatedCallsAreIndependent() {
        ChipColorUpImpl impl = new ChipColorUpImpl();
        assertChips(impl.colorUp(137), 1, 1, 2, 2);
        assertChips(impl.colorUp(6), 0, 0, 1, 1);
        assertChips(impl.colorUp(137), 1, 1, 2, 2);
    }

    // ---------------------------------------------------------------
    // R2 - exactly the four keys, including zero counts
    // ---------------------------------------------------------------

    @Test
    @DisplayName("R2: map contains exactly keys 100, 25, 5, 1 for a mixed amount")
    void r2_exactKeySetForMixedAmount() {
        Map<Integer, Integer> result = colorUp(137);
        assertEquals(new HashSet<>(DESCENDING_KEYS), result.keySet());
    }

    @Test
    @DisplayName("R2: zero-count keys are present (amount 100 has 25, 5 and 1 with count 0)")
    void r2_zeroCountKeysPresentForHundred() {
        Map<Integer, Integer> result = colorUp(100);
        assertEquals(new HashSet<>(DESCENDING_KEYS), result.keySet());
        assertTrue(result.containsKey(25));
        assertTrue(result.containsKey(5));
        assertTrue(result.containsKey(1));
        assertEquals(Integer.valueOf(0), result.get(25));
        assertEquals(Integer.valueOf(0), result.get(5));
        assertEquals(Integer.valueOf(0), result.get(1));
    }

    @Test
    @DisplayName("R2: zero-count keys are present (amount 1 has 100, 25 and 5 with count 0)")
    void r2_zeroCountKeysPresentForOne() {
        Map<Integer, Integer> result = colorUp(1);
        assertEquals(new HashSet<>(DESCENDING_KEYS), result.keySet());
        assertEquals(Integer.valueOf(0), result.get(100));
        assertEquals(Integer.valueOf(0), result.get(25));
        assertEquals(Integer.valueOf(0), result.get(5));
    }

    @ParameterizedTest(name = "R2: amount {0} yields exactly four keys with non-null values")
    @ValueSource(ints = {0, 1, 5, 25, 100, 137, 999})
    void r2_alwaysFourNonNullKeys(int amount) {
        Map<Integer, Integer> result = colorUp(amount);
        assertEquals(4, result.size());
        Set<Integer> expected = new HashSet<>(DESCENDING_KEYS);
        assertEquals(expected, result.keySet());
        for (Integer key : DESCENDING_KEYS) {
            assertNotNull(result.get(key), "value for key " + key + " must not be null");
        }
    }

    // ---------------------------------------------------------------
    // R3 - iteration order 100, 25, 5, 1
    // ---------------------------------------------------------------

    @Test
    @DisplayName("R3: iterating keySet gives 100, 25, 5, 1 for the spec example")
    void r3_keyIterationOrderDescending() {
        List<Integer> keys = new ArrayList<>(colorUp(137).keySet());
        assertEquals(DESCENDING_KEYS, keys);
    }

    @Test
    @DisplayName("R3: iterating entrySet gives keys 100, 25, 5, 1 with matching counts")
    void r3_entryIterationOrderDescending() {
        List<Integer> keys = new ArrayList<>();
        List<Integer> counts = new ArrayList<>();
        for (Map.Entry<Integer, Integer> e : colorUp(137).entrySet()) {
            keys.add(e.getKey());
            counts.add(e.getValue());
        }
        assertEquals(DESCENDING_KEYS, keys);
        assertEquals(Arrays.asList(1, 1, 2, 2), counts);
    }

    @ParameterizedTest(name = "R3: amount {0} iterates keys in order 100, 25, 5, 1")
    @ValueSource(ints = {0, 1, 4, 5, 25, 99, 100, 101, 1234})
    void r3_orderHoldsForVariousAmounts(int amount) {
        assertEquals(DESCENDING_KEYS, new ArrayList<>(colorUp(amount).keySet()));
    }

    // ---------------------------------------------------------------
    // R4 - zero amount
    // ---------------------------------------------------------------

    @Test
    @DisplayName("R4: amount 0 returns all four keys with count 0")
    void r4_zeroReturnsAllZeroCounts() {
        assertChips(colorUp(0), 0, 0, 0, 0);
    }

    @Test
    @DisplayName("R4: amount 0 still iterates keys in order 100, 25, 5, 1")
    void r4_zeroKeysInDescendingOrder() {
        assertEquals(DESCENDING_KEYS, new ArrayList<>(colorUp(0).keySet()));
    }

    @Test
    @DisplayName("R4/R5: amount 0 does not throw")
    void r4_zeroDoesNotThrow() {
        assertDoesNotThrow(() -> colorUp(0));
    }

    // ---------------------------------------------------------------
    // R5 - negative amount throws IllegalArgumentException
    // ---------------------------------------------------------------

    @Test
    @DisplayName("R5: amount -1 (one step below 0) throws IllegalArgumentException")
    void r5_minusOneThrows() {
        assertThrows(IllegalArgumentException.class, () -> colorUp(-1));
    }

    @Test
    @DisplayName("R5: amount -137 throws IllegalArgumentException")
    void r5_negativeExampleThrows() {
        assertThrows(IllegalArgumentException.class, () -> colorUp(-137));
    }

    @Test
    @DisplayName("R5: amount -100 throws IllegalArgumentException")
    void r5_negativeHundredThrows() {
        assertThrows(IllegalArgumentException.class, () -> colorUp(-100));
    }

    @Test
    @DisplayName("R5: Integer.MIN_VALUE throws IllegalArgumentException")
    void r5_minIntThrows() {
        assertThrows(IllegalArgumentException.class, () -> colorUp(Integer.MIN_VALUE));
    }

    @Test
    @DisplayName("R5: instance still works correctly after a rejected negative amount")
    void r5_instanceUsableAfterRejection() {
        ChipColorUpImpl impl = new ChipColorUpImpl();
        assertThrows(IllegalArgumentException.class, () -> impl.colorUp(-5));
        assertChips(impl.colorUp(137), 1, 1, 2, 2);
    }
}
```
