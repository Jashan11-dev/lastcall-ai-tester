Here is a JUnit 5 test class for `TipCalculatorImpl`. I worked out every expected value by hand from the specification.

Checklist coverage:
- **Requirements:** R1 to R5 each have tests, and the requirement ID is in each test name.
- **Examples:** the 37.5 -> 38 example is asserted exactly (bill 250 at 15%, and bill 1250 at 3%).
- **Boundaries:** percent is tested at -1, 0, 1, 99, 100 and 101. Bill is tested at -1, 0 and 1, and near the maximum at 9,999,999 and 10,000,000.
- **Invalid input:** `assertThrows(IllegalArgumentException.class, ...)` is used for a percent below 0, a percent above 100 and a negative bill, plus extreme values like `Integer.MIN_VALUE` and `Integer.MAX_VALUE`.
- **Special values:** a zero bill, a zero percent, 100 percent, a bill of 1 cent and the 10,000,000-cent maximum.
- **Rounding:** exact halves (0.5, 1.5, 37.5, 4,999,999.5) and values just below and just above .5 (0.49 / 0.51, 37.35 / 37.65, 1.49).
- **State:** the class has no state. One test checks that a rejected call does not affect the next valid call, and that repeated calls give the same result.

```java
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;
import org.junit.jupiter.params.provider.ValueSource;

class TipCalculatorTest {

    private TipCalculator calc;

    @BeforeEach
    void setUp() {
        calc = new TipCalculatorImpl();
    }

    // ---------------------------------------------------------------
    // R1: billCents * percent / 100, rounded to nearest, halves round up
    // ---------------------------------------------------------------

    @Test
    @DisplayName("R1: spec example - 37.5 cents rounds up to 38 (250 at 15%)")
    void r1_specExample_37point5RoundsUpTo38() {
        // 250 * 15 / 100 = 37.5 -> 38
        assertEquals(38, calc.tipCents(250, 15));
    }

    @Test
    @DisplayName("R1: 37.5 cents rounds up to 38 (1250 at 3%)")
    void r1_anotherExactHalf_37point5RoundsUpTo38() {
        // 1250 * 3 / 100 = 37.5 -> 38
        assertEquals(38, calc.tipCents(1250, 3));
    }

    @Test
    @DisplayName("R1: exact result with no rounding needed")
    void r1_exactResult_noRounding() {
        // 1000 * 15 / 100 = 150
        assertEquals(150, calc.tipCents(1000, 15));
    }

    @Test
    @DisplayName("R1: another exact result (2000 at 18%)")
    void r1_exactResult_2000at18() {
        // 2000 * 18 / 100 = 360
        assertEquals(360, calc.tipCents(2000, 18));
    }

    @Test
    @DisplayName("R1: value just below a half rounds down (37.35 -> 37)")
    void r1_justBelowHalfRegion_roundsDown() {
        // 249 * 15 / 100 = 37.35 -> 37
        assertEquals(37, calc.tipCents(249, 15));
    }

    @Test
    @DisplayName("R1: value above a half rounds up (37.65 -> 38)")
    void r1_aboveHalf_roundsUp() {
        // 251 * 15 / 100 = 37.65 -> 38
        assertEquals(38, calc.tipCents(251, 15));
    }

    @Test
    @DisplayName("R1: 0.5 cents rounds up to 1")
    void r1_halfCent_roundsUpToOne() {
        // 50 * 1 / 100 = 0.5 -> 1
        assertEquals(1, calc.tipCents(50, 1));
    }

    @Test
    @DisplayName("R1: 0.49 cents rounds down to 0")
    void r1_justBelowHalfCent_roundsDownToZero() {
        // 49 * 1 / 100 = 0.49 -> 0
        assertEquals(0, calc.tipCents(49, 1));
    }

    @Test
    @DisplayName("R1: 0.51 cents rounds up to 1")
    void r1_justAboveHalfCent_roundsUpToOne() {
        // 51 * 1 / 100 = 0.51 -> 1
        assertEquals(1, calc.tipCents(51, 1));
    }

    @Test
    @DisplayName("R1: 1.5 cents rounds up to 2 (not banker's rounding to even)")
    void r1_onePointFive_roundsUpToTwo() {
        // 150 * 1 / 100 = 1.5 -> 2
        assertEquals(2, calc.tipCents(150, 1));
    }

    @Test
    @DisplayName("R1: 2.5 cents rounds up to 3 (not banker's rounding to even)")
    void r1_twoPointFive_roundsUpToThree() {
        // 250 * 1 / 100 = 2.5 -> 3
        assertEquals(3, calc.tipCents(250, 1));
    }

    @Test
    @DisplayName("R1: 1.49 cents rounds down to 1")
    void r1_onePointFourNine_roundsDownToOne() {
        // 149 * 1 / 100 = 1.49 -> 1
        assertEquals(1, calc.tipCents(149, 1));
    }

    @Test
    @DisplayName("R1: 1-cent bill at 50% is 0.5 -> 1")
    void r1_oneCentAtFiftyPercent_roundsUpToOne() {
        assertEquals(1, calc.tipCents(1, 50));
    }

    @Test
    @DisplayName("R1: 1-cent bill at 49% is 0.49 -> 0")
    void r1_oneCentAtFortyNinePercent_roundsDownToZero() {
        assertEquals(0, calc.tipCents(1, 49));
    }

    @Test
    @DisplayName("R1: 1-cent bill at 51% is 0.51 -> 1")
    void r1_oneCentAtFiftyOnePercent_roundsUpToOne() {
        assertEquals(1, calc.tipCents(1, 51));
    }

    @ParameterizedTest(name = "R1: tipCents({0}, {1}) = {2}")
    @CsvSource({
            "100, 15, 15",    // 15.0
            "333, 10, 33",    // 33.3 -> 33
            "335, 10, 34",    // 33.5 -> 34
            "337, 10, 34",    // 33.7 -> 34
            "4567, 18, 822",  // 822.06 -> 822
            "4575, 20, 915",  // 915.0
            "1, 1, 0",        // 0.01 -> 0
            "99, 1, 1",       // 0.99 -> 1
            "10, 5, 1",       // 0.5 -> 1
            "30, 5, 2"        // 1.5 -> 2
    })
    void r1_handComputedTable(int bill, int percent, int expected) {
        assertEquals(expected, calc.tipCents(bill, percent));
    }

    // ---------------------------------------------------------------
    // R2: percent 0..100 inclusive is valid
    // ---------------------------------------------------------------

    @Test
    @DisplayName("R2: percent 0 is valid and gives 0 tip")
    void r2_percentZero_isValidAndReturnsZero() {
        assertEquals(0, calc.tipCents(1234, 0));
    }

    @Test
    @DisplayName("R2: percent 1 (one step inside lower bound) is valid")
    void r2_percentOne_isValid() {
        // 1234 * 1 / 100 = 12.34 -> 12
        assertEquals(12, calc.tipCents(1234, 1));
    }

    @Test
    @DisplayName("R2: percent 100 is valid and returns the full bill")
    void r2_percentHundred_isValidAndReturnsFullBill() {
        assertEquals(1234, calc.tipCents(1234, 100));
    }

    @Test
    @DisplayName("R2: percent 99 (one step inside upper bound) is valid")
    void r2_percentNinetyNine_isValid() {
        // 1234 * 99 / 100 = 1221.66 -> 1222
        assertEquals(1222, calc.tipCents(1234, 99));
    }

    @Test
    @DisplayName("R2: percent 100 on a 1-cent bill returns 1")
    void r2_percentHundred_oneCentBill() {
        assertEquals(1, calc.tipCents(1, 100));
    }

    // ---------------------------------------------------------------
    // R3: percent < 0 or > 100 -> IllegalArgumentException
    // ---------------------------------------------------------------

    @Test
    @DisplayName("R3: percent -1 (just below range) throws IllegalArgumentException")
    void r3_percentMinusOne_throws() {
        assertThrows(IllegalArgumentException.class, () -> calc.tipCents(1000, -1));
    }

    @Test
    @DisplayName("R3: percent 101 (just above range) throws IllegalArgumentException")
    void r3_percentHundredOne_throws() {
        assertThrows(IllegalArgumentException.class, () -> calc.tipCents(1000, 101));
    }

    @ParameterizedTest(name = "R3: percent {0} throws")
    @ValueSource(ints = {-100, -50, 150, 1000, Integer.MIN_VALUE, Integer.MAX_VALUE})
    void r3_percentFarOutOfRange_throws(int percent) {
        assertThrows(IllegalArgumentException.class, () -> calc.tipCents(1000, percent));
    }

    @Test
    @DisplayName("R3: invalid percent throws even when the bill is 0")
    void r3_invalidPercentWithZeroBill_throws() {
        assertThrows(IllegalArgumentException.class, () -> calc.tipCents(0, 101));
    }

    @Test
    @DisplayName("R3: negative percent throws even when the bill is 0")
    void r3_negativePercentWithZeroBill_throws() {
        assertThrows(IllegalArgumentException.class, () -> calc.tipCents(0, -1));
    }

    // ---------------------------------------------------------------
    // R4: bill 0 allowed (tip 0); negative bill -> IllegalArgumentException
    // ---------------------------------------------------------------

    @Test
    @DisplayName("R4: bill 0 is allowed and gives tip 0")
    void r4_zeroBill_returnsZero() {
        assertEquals(0, calc.tipCents(0, 15));
    }

    @Test
    @DisplayName("R4: bill 0 at 100% gives tip 0")
    void r4_zeroBillAtHundredPercent_returnsZero() {
        assertEquals(0, calc.tipCents(0, 100));
    }

    @Test
    @DisplayName("R4: bill 0 at 0% gives tip 0")
    void r4_zeroBillAtZeroPercent_returnsZero() {
        assertEquals(0, calc.tipCents(0, 0));
    }

    @Test
    @DisplayName("R4: bill 1 (one step above 0) is valid")
    void r4_oneCentBill_isValid() {
        // 1 * 20 / 100 = 0.2 -> 0
        assertEquals(0, calc.tipCents(1, 20));
    }

    @Test
    @DisplayName("R4: bill -1 (one step below 0) throws IllegalArgumentException")
    void r4_billMinusOne_throws() {
        assertThrows(IllegalArgumentException.class, () -> calc.tipCents(-1, 15));
    }

    @Test
    @DisplayName("R4: negative bill throws even at 0%")
    void r4_negativeBillAtZeroPercent_throws() {
        assertThrows(IllegalArgumentException.class, () -> calc.tipCents(-1, 0));
    }

    @ParameterizedTest(name = "R4: bill {0} throws")
    @ValueSource(ints = {-100, -250, -10_000_000, Integer.MIN_VALUE})
    void r4_negativeBills_throw(int bill) {
        assertThrows(IllegalArgumentException.class, () -> calc.tipCents(bill, 15));
    }

    @Test
    @DisplayName("R3/R4: negative bill and invalid percent together throw IllegalArgumentException")
    void r3r4_bothInvalid_throws() {
        assertThrows(IllegalArgumentException.class, () -> calc.tipCents(-1, 101));
    }

    // ---------------------------------------------------------------
    // R5: bills up to 10,000,000 cents without overflow
    // ---------------------------------------------------------------

    @Test
    @DisplayName("R5: max bill at 100% returns 10,000,000")
    void r5_maxBillAtHundredPercent() {
        assertEquals(10_000_000, calc.tipCents(10_000_000, 100));
    }

    @Test
    @DisplayName("R5: max bill at 15% returns 1,500,000")
    void r5_maxBillAtFifteenPercent() {
        assertEquals(1_500_000, calc.tipCents(10_000_000, 15));
    }

    @Test
    @DisplayName("R5: max bill at 99% returns 9,900,000")
    void r5_maxBillAtNinetyNinePercent() {
        assertEquals(9_900_000, calc.tipCents(10_000_000, 99));
    }

    @Test
    @DisplayName("R5: max bill at 0% returns 0")
    void r5_maxBillAtZeroPercent() {
        assertEquals(0, calc.tipCents(10_000_000, 0));
    }

    @Test
    @DisplayName("R5: max bill at 1% returns 100,000")
    void r5_maxBillAtOnePercent() {
        assertEquals(100_000, calc.tipCents(10_000_000, 1));
    }

    @Test
    @DisplayName("R5: 9,999,999 at 50% is an exact half (4,999,999.5) -> 5,000,000")
    void r5_nearMaxExactHalf_roundsUp() {
        assertEquals(5_000_000, calc.tipCents(9_999_999, 50));
    }

    @Test
    @DisplayName("R5: 9,999,999 at 100% returns 9,999,999")
    void r5_nearMaxAtHundredPercent() {
        assertEquals(9_999_999, calc.tipCents(9_999_999, 100));
    }

    @Test
    @DisplayName("R5: 9,999,999 at 15% is 1,499,999.85 -> 1,500,000")
    void r5_nearMaxAtFifteenPercent_roundsUp() {
        assertEquals(1_500_000, calc.tipCents(9_999_999, 15));
    }

    @Test
    @DisplayName("R5: 9,999,999 at 99% is 9,899,999.01 -> 9,899,999")
    void r5_nearMaxAtNinetyNinePercent_roundsDown() {
        assertEquals(9_899_999, calc.tipCents(9_999_999, 99));
    }

    @Test
    @DisplayName("R5: 9,999,950 at 1% is 99,999.5 -> 100,000")
    void r5_largeBillExactHalfAtOnePercent() {
        assertEquals(100_000, calc.tipCents(9_999_950, 1));
    }

    // ---------------------------------------------------------------
    // Sequences: stateless behaviour, including after a rejected call
    // ---------------------------------------------------------------

    @Test
    @DisplayName("Sequence: a rejected call does not affect the next valid call")
    void sequence_rejectedCallDoesNotAffectLaterCalls() {
        assertEquals(38, calc.tipCents(250, 15));
        assertThrows(IllegalArgumentException.class, () -> calc.tipCents(250, 101));
        assertEquals(38, calc.tipCents(250, 15));
        assertThrows(IllegalArgumentException.class, () -> calc.tipCents(-250, 15));
        assertEquals(38, calc.tipCents(250, 15));
    }

    @Test
    @DisplayName("Sequence: repeated and interleaved calls return consistent results")
    void sequence_repeatedCallsAreConsistent() {
        assertEquals(150, calc.tipCents(1000, 15));
        assertEquals(0, calc.tipCents(0, 50));
        assertEquals(1, calc.tipCents(50, 1));
        assertEquals(150, calc.tipCents(1000, 15));
    }
}
```

Notes on what I did not assume:
- The spec does not say what happens for bills above 10,000,000 cents. I did not test them, because the spec neither requires a result nor requires an exception for them.
- When both inputs are invalid, the spec only says an `IllegalArgumentException` must be thrown. I only assert the exception type, not which check fires first or what the message says.
