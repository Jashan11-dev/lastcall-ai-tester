Below is a JUnit 5 test class for `ParLevelOrderingImpl`. I worked out every expected value by hand from the specification:

- **R1**: on hand equal to par, above par, and both zero all give 0.
- **R2**: the spec example (5, 12, 6) → 12. Shortfall boundaries around a case: shortfall = caseSize - 1, caseSize, caseSize + 1, 2·caseSize, 2·caseSize + 1. Shortfall of 1. Case size 1 (no rounding).
- **R3**: the result is a multiple of `caseSize` for a range of inputs.
- **R4**: negative `onHand`/`parLevel` (-1, the boundary just outside), `caseSize` 0 and -1, and `Integer.MIN_VALUE`. Also checks that the valid edges (0 and caseSize 1) are accepted. The validation is stated without conditions, so invalid arguments must throw even when R1 would otherwise return 0.
- **Large values**: par of `Integer.MAX_VALUE` with case size 1 (the result still fits in an `int`).

```java
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;

import static org.junit.jupiter.api.Assertions.assertDoesNotThrow;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

class ParLevelOrderingTest {

    private final ParLevelOrdering ordering = new ParLevelOrderingImpl();

    // ---------------------------------------------------------------
    // R1: onHand >= parLevel -> 0
    // ---------------------------------------------------------------

    @Test
    @DisplayName("R1: onHand equal to parLevel returns 0")
    void r1_onHandEqualToPar_returnsZero() {
        assertEquals(0, ordering.bottlesToOrder(12, 12, 6));
    }

    @Test
    @DisplayName("R1: onHand one above parLevel returns 0")
    void r1_onHandOneAbovePar_returnsZero() {
        assertEquals(0, ordering.bottlesToOrder(13, 12, 6));
    }

    @Test
    @DisplayName("R1: onHand far above parLevel returns 0")
    void r1_onHandFarAbovePar_returnsZero() {
        assertEquals(0, ordering.bottlesToOrder(100, 12, 6));
    }

    @Test
    @DisplayName("R1: onHand 0 and parLevel 0 returns 0")
    void r1_bothZero_returnsZero() {
        assertEquals(0, ordering.bottlesToOrder(0, 0, 6));
    }

    @Test
    @DisplayName("R1: onHand above parLevel 0 returns 0")
    void r1_parZeroOnHandPositive_returnsZero() {
        assertEquals(0, ordering.bottlesToOrder(5, 0, 6));
    }

    @Test
    @DisplayName("R1: onHand equal to parLevel at Integer.MAX_VALUE returns 0")
    void r1_bothMaxValue_returnsZero() {
        assertEquals(0, ordering.bottlesToOrder(Integer.MAX_VALUE, Integer.MAX_VALUE, 6));
    }

    // ---------------------------------------------------------------
    // R2: shortfall rounded UP to whole cases, returned as bottles
    // ---------------------------------------------------------------

    @Test
    @DisplayName("R2 example: (5, 12, 6) -> shortfall 7 -> 2 cases -> 12")
    void r2_specExample_returns12() {
        assertEquals(12, ordering.bottlesToOrder(5, 12, 6));
    }

    @Test
    @DisplayName("R2: onHand one below parLevel (shortfall 1) orders one full case")
    void r2_shortfallOne_ordersOneCase() {
        assertEquals(6, ordering.bottlesToOrder(11, 12, 6));
    }

    @Test
    @DisplayName("R2: shortfall one less than caseSize rounds up to one case")
    void r2_shortfallCaseSizeMinusOne_ordersOneCase() {
        // shortfall 5, caseSize 6 -> 1 case -> 6
        assertEquals(6, ordering.bottlesToOrder(7, 12, 6));
    }

    @Test
    @DisplayName("R2: shortfall exactly caseSize orders exactly one case")
    void r2_shortfallExactlyCaseSize_ordersOneCase() {
        // shortfall 6, caseSize 6 -> 1 case -> 6
        assertEquals(6, ordering.bottlesToOrder(6, 12, 6));
    }

    @Test
    @DisplayName("R2: shortfall one more than caseSize rounds up to two cases")
    void r2_shortfallCaseSizePlusOne_ordersTwoCases() {
        // shortfall 7, caseSize 6 -> 2 cases -> 12
        assertEquals(12, ordering.bottlesToOrder(5, 12, 6));
    }

    @Test
    @DisplayName("R2: shortfall exactly two cases orders exactly two cases")
    void r2_shortfallExactlyTwoCases_ordersTwoCases() {
        // shortfall 12, caseSize 6 -> 2 cases -> 12
        assertEquals(12, ordering.bottlesToOrder(0, 12, 6));
    }

    @Test
    @DisplayName("R2: shortfall one more than two cases rounds up to three cases")
    void r2_shortfallTwoCasesPlusOne_ordersThreeCases() {
        // shortfall 13, caseSize 6 -> 3 cases -> 18
        assertEquals(18, ordering.bottlesToOrder(0, 13, 6));
    }

    @Test
    @DisplayName("R2: shortfall just over half a case still rounds up (not to nearest)")
    void r2_shortfallJustOverHalfCase_roundsUp() {
        // shortfall 7, caseSize 12 -> 1 case -> 12
        assertEquals(12, ordering.bottlesToOrder(5, 12, 12));
    }

    @Test
    @DisplayName("R2: shortfall exactly half a case rounds up to one case")
    void r2_shortfallExactlyHalfCase_roundsUp() {
        // shortfall 6, caseSize 12 -> 1 case -> 12
        assertEquals(12, ordering.bottlesToOrder(6, 12, 12));
    }

    @Test
    @DisplayName("R2: shortfall just under half a case rounds up, not down to 0")
    void r2_shortfallJustUnderHalfCase_roundsUp() {
        // shortfall 5, caseSize 12 -> 1 case -> 12
        assertEquals(12, ordering.bottlesToOrder(7, 12, 12));
    }

    @Test
    @DisplayName("R2: 1.5 cases of shortfall rounds up to 2 cases")
    void r2_shortfallOneAndHalfCases_roundsUpToTwo() {
        // shortfall 9, caseSize 6 -> 2 cases -> 12
        assertEquals(12, ordering.bottlesToOrder(3, 12, 6));
    }

    @Test
    @DisplayName("R2: caseSize 1 returns exactly the shortfall")
    void r2_caseSizeOne_returnsShortfall() {
        assertEquals(7, ordering.bottlesToOrder(5, 12, 1));
    }

    @Test
    @DisplayName("R2: onHand 0 uses full parLevel as shortfall")
    void r2_onHandZero_shortfallIsParLevel() {
        // shortfall 10, caseSize 4 -> 3 cases -> 12
        assertEquals(12, ordering.bottlesToOrder(0, 10, 4));
    }

    @Test
    @DisplayName("R2: caseSize larger than shortfall orders one case")
    void r2_caseSizeLargerThanShortfall_ordersOneCase() {
        // shortfall 2, caseSize 24 -> 1 case -> 24
        assertEquals(24, ordering.bottlesToOrder(10, 12, 24));
    }

    @Test
    @DisplayName("R2: parLevel 1 with onHand 0 orders one case")
    void r2_parOneOnHandZero_ordersOneCase() {
        assertEquals(6, ordering.bottlesToOrder(0, 1, 6));
    }

    @Test
    @DisplayName("R2: maximum parLevel with caseSize 1 returns Integer.MAX_VALUE")
    void r2_maxParLevelCaseSizeOne_returnsMax() {
        assertEquals(Integer.MAX_VALUE, ordering.bottlesToOrder(0, Integer.MAX_VALUE, 1));
    }

    // ---------------------------------------------------------------
    // R3: result is always a multiple of caseSize
    // ---------------------------------------------------------------

    @ParameterizedTest(name = "R3: bottlesToOrder({0}, {1}, {2}) is a multiple of {2}")
    @CsvSource({
            "0, 1, 6",
            "5, 12, 6",
            "11, 12, 6",
            "0, 13, 6",
            "3, 20, 7",
            "0, 100, 24",
            "12, 12, 6",
            "20, 12, 6",
            "1, 50, 12",
            "4, 5, 1"
    })
    void r3_resultIsMultipleOfCaseSize(int onHand, int parLevel, int caseSize) {
        int result = ordering.bottlesToOrder(onHand, parLevel, caseSize);
        assertEquals(0, result % caseSize);
    }

    @Test
    @DisplayName("R3: (3, 20, 7) -> shortfall 17 -> 3 cases -> 21, a multiple of 7")
    void r3_specificValueMultipleOfSeven() {
        assertEquals(21, ordering.bottlesToOrder(3, 20, 7));
    }

    // ---------------------------------------------------------------
    // R4: invalid input -> IllegalArgumentException
    // ---------------------------------------------------------------

    @Test
    @DisplayName("R4: onHand -1 throws IllegalArgumentException")
    void r4_onHandMinusOne_throws() {
        assertThrows(IllegalArgumentException.class,
                () -> ordering.bottlesToOrder(-1, 12, 6));
    }

    @Test
    @DisplayName("R4: onHand Integer.MIN_VALUE throws IllegalArgumentException")
    void r4_onHandMinValue_throws() {
        assertThrows(IllegalArgumentException.class,
                () -> ordering.bottlesToOrder(Integer.MIN_VALUE, 12, 6));
    }

    @Test
    @DisplayName("R4: parLevel -1 throws IllegalArgumentException")
    void r4_parLevelMinusOne_throws() {
        assertThrows(IllegalArgumentException.class,
                () -> ordering.bottlesToOrder(5, -1, 6));
    }

    @Test
    @DisplayName("R4: parLevel -1 with onHand 0 throws (even though onHand >= parLevel)")
    void r4_parLevelNegativeOnHandZero_throws() {
        assertThrows(IllegalArgumentException.class,
                () -> ordering.bottlesToOrder(0, -1, 6));
    }

    @Test
    @DisplayName("R4: parLevel Integer.MIN_VALUE throws IllegalArgumentException")
    void r4_parLevelMinValue_throws() {
        assertThrows(IllegalArgumentException.class,
                () -> ordering.bottlesToOrder(5, Integer.MIN_VALUE, 6));
    }

    @Test
    @DisplayName("R4: both onHand and parLevel negative throws")
    void r4_bothNegative_throws() {
        assertThrows(IllegalArgumentException.class,
                () -> ordering.bottlesToOrder(-5, -1, 6));
    }

    @Test
    @DisplayName("R4: caseSize 0 throws IllegalArgumentException")
    void r4_caseSizeZero_throws() {
        assertThrows(IllegalArgumentException.class,
                () -> ordering.bottlesToOrder(5, 12, 0));
    }

    @Test
    @DisplayName("R4: caseSize -1 throws IllegalArgumentException")
    void r4_caseSizeMinusOne_throws() {
        assertThrows(IllegalArgumentException.class,
                () -> ordering.bottlesToOrder(5, 12, -1));
    }

    @Test
    @DisplayName("R4: caseSize Integer.MIN_VALUE throws IllegalArgumentException")
    void r4_caseSizeMinValue_throws() {
        assertThrows(IllegalArgumentException.class,
                () -> ordering.bottlesToOrder(5, 12, Integer.MIN_VALUE));
    }

    @Test
    @DisplayName("R4: caseSize 0 throws even when onHand >= parLevel")
    void r4_caseSizeZeroWhenAtPar_throws() {
        assertThrows(IllegalArgumentException.class,
                () -> ordering.bottlesToOrder(12, 12, 0));
    }

    @Test
    @DisplayName("R4: caseSize -1 throws even when onHand > parLevel")
    void r4_caseSizeNegativeWhenAbovePar_throws() {
        assertThrows(IllegalArgumentException.class,
                () -> ordering.bottlesToOrder(20, 12, -1));
    }

    @Test
    @DisplayName("R4: negative onHand throws even when caseSize is valid and parLevel 0")
    void r4_negativeOnHandParZero_throws() {
        assertThrows(IllegalArgumentException.class,
                () -> ordering.bottlesToOrder(-1, 0, 6));
    }

    // R4 boundaries: valid edge values must NOT throw

    @Test
    @DisplayName("R4 boundary: onHand 0 is valid")
    void r4_onHandZero_isValid() {
        assertDoesNotThrow(() -> ordering.bottlesToOrder(0, 12, 6));
    }

    @Test
    @DisplayName("R4 boundary: parLevel 0 is valid and returns 0")
    void r4_parLevelZero_isValid() {
        assertEquals(0, ordering.bottlesToOrder(0, 0, 6));
    }

    @Test
    @DisplayName("R4 boundary: caseSize 1 is valid")
    void r4_caseSizeOne_isValid() {
        assertEquals(12, ordering.bottlesToOrder(0, 12, 1));
    }

    @Test
    @DisplayName("R4 boundary: caseSize 1 is valid when onHand >= parLevel")
    void r4_caseSizeOneAtPar_isValidReturnsZero() {
        assertEquals(0, ordering.bottlesToOrder(12, 12, 1));
    }
}
```
