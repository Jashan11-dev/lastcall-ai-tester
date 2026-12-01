Here is a JUnit 5 test class for `TipCalculatorImpl`. I worked out every expected value by hand from the specification.

Before writing, I went through the checklist:

- **Requirements:** every test method name starts with its requirement ID (R1 to R5).
- **Examples:** the spec's example (37.5 cents becomes 38) is an exact assertion: 250 * 15 / 100 = 37.5, so the answer is 38.
- **Boundaries:** percent is tested at -1 / 0 / 1 and 99 / 100 / 101. The bill is tested at -1 / 0 / 1 and near the 10,000,000 limit.
- **Invalid input:** negative percent, percent over 100, negative bill, and both invalid at once. All of these use `assertThrows(IllegalArgumentException.class, ...)`.
- **Special values:** a zero bill, zero percent, 100 percent and the largest required bill.
- **Rounding:** fractional parts of .01, .49, .50, .51 and .99, plus large values that end in exactly .5.
- **State:** the class has no stated state. I still check that a rejected call doesn't affect the next valid call, and that repeated calls give the same result.
- **Specification only:** I don't test behaviour the spec doesn't define, such as bills above 10,000,000.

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
    // R1 - billCents * percent / 100, rounded to nearest, halves up
    // ---------------------------------------------------------------

    @Test
    @DisplayName("R1 spec example: 37.5 cents rounds up to 38 (250 * 15%)")
    void r1_specExample_exactHalfRoundsUpTo38() {
        // 250 * 15 = 3750 -> 37.50 -> 38
        assertEquals(38, calc.tipCents(250, 15));
    }

    @Test
    @DisplayName("R1 exact result with no rounding needed")
    void r1_exactResult_noRounding() {
        // 1000 * 15 = 15000 -> 150.00
        assertEquals(150, calc.tipCents(1000, 15));
    }

    @Test
    @DisplayName("R1 fractional part .49 rounds down")
    void r1_fractionJustBelowHalf_roundsDown() {
        // 149 * 1 = 149 -> 1.49 -> 1
        assertEquals(1, calc.tipCents(149, 1));
    }

    @Test
    @DisplayName("R1 fractional part exactly .50 rounds up")
    void r1_fractionExactlyHalf_roundsUp() {
        // 150 * 1 = 150 -> 1.50 -> 2
        assertEquals(2, calc.tipCents(150, 1));
    }

    @Test
    @DisplayName("R1 fractional part .51 rounds up")
    void r1_fractionJustAboveHalf_roundsUp() {
        // 151 * 1 = 151 -> 1.51 -> 2
        assertEquals(2, calc.tipCents(151, 1));
    }

    @Test
    @DisplayName("R1 tip below one cent: 0.49 rounds to 0")
    void r1_subCentBelowHalf_roundsToZero() {
        // 49 * 1 = 49 -> 0.49 -> 0
        assertEquals(0, calc.tipCents(49, 1));
    }

    @Test
    @DisplayName("R1 tip of exactly half a cent rounds up to 1")
    void r1_subCentExactlyHalf_roundsToOne() {
        // 50 * 1 = 50 -> 0.50 -> 1
        assertEquals(1, calc.tipCents(50, 1));
    }

    @Test
    @DisplayName("R1 tip of 0.51 cents rounds up to 1")
    void r1_subCentAboveHalf_roundsToOne() {
        // 51 * 1 = 51 -> 0.51 -> 1
        assertEquals(1, calc.tipCents(51, 1));
    }

    @Test
    @DisplayName("R1 tip of 0.01 cents rounds down to 0")
    void r1_tinyFraction_roundsDown() {
        // 1 * 1 = 1 -> 0.01 -> 0
        assertEquals(0, calc.tipCents(1, 1));
    }

    @Test
    @DisplayName("R1 tip of 0.99 cents rounds up to 1")
    void r1_largeFraction_roundsUp() {
        // 99 * 1 = 99 -> 0.99 -> 1
        assertEquals(1, calc.tipCents(99, 1));
    }

    @Test
    @DisplayName("R1 one-cent bill at 50% is exactly half and rounds up to 1")
    void r1_oneCentBillFiftyPercent_roundsUp() {
        // 1 * 50 = 50 -> 0.50 -> 1
        assertEquals(1, calc.tipCents(1, 50));
    }

    @Test
    @DisplayName("R1 .89 fraction rounds up (333 * 33%)")
    void r1_fractionPoint89_roundsUp() {
        // 333 * 33 = 10989 -> 109.89 -> 110
        assertEquals(110, calc.tipCents(333, 33));
    }

    @Test
    @DisplayName("R1 .35 fraction rounds down (249 * 15%)")
    void r1_fractionPoint35_roundsDown() {
        // 249 * 15 = 3735 -> 37.35 -> 37
        assertEquals(37, calc.tipCents(249, 15));
    }

    @ParameterizedTest(name = "R1 tipCents({0}, {1}) = {2}")
    @CsvSource({
            "250, 15, 38",   // 37.50 -> 38
            "250, 18, 45",   // 45.00 -> 45
            "250, 20, 50",   // 50.00 -> 50
            "1234, 15, 185", // 185.10 -> 185
            "1234, 18, 222", // 222.12 -> 222
            "1234, 20, 247", // 246.80 -> 247
            "4550, 15, 683", // 682.50 -> 683
            "999, 10, 100",  // 99.90 -> 100
            "105, 10, 11",   // 10.50 -> 11
            "104, 10, 10"    // 10.40 -> 10
    })
    void r1_handComputedTable(int bill, int percent, int expected) {
        assertEquals(expected, calc.tipCents(bill, percent));
    }

    // ---------------------------------------------------------------
    // R2 - percent between 0 and 100 inclusive, both ends valid
    // ---------------------------------------------------------------

    @Test
    @DisplayName("R2 percent 0 (lower boundary) is valid and gives 0")
    void r2_percentZero_isValidAndReturnsZero() {
        assertEquals(0, calc.tipCents(1000, 0));
    }

    @Test
    @DisplayName("R2 percent 1 (one step inside lower boundary) is valid")
    void r2_percentOne_isValid() {
        // 1000 * 1 = 1000 -> 10.00
        assertEquals(10, calc.tipCents(1000, 1));
    }

    @Test
    @DisplayName("R2 percent 99 (one step inside upper boundary) is valid")
    void r2_percentNinetyNine_isValid() {
        // 1000 * 99 = 99000 -> 990.00
        assertEquals(990, calc.tipCents(1000, 99));
    }

    @Test
    @DisplayName("R2 percent 100 (upper boundary) is valid and returns the full bill")
    void r2_percentHundred_isValidAndReturnsFullBill() {
        assertEquals(1000, calc.tipCents(1000, 100));
    }

    @Test
    @DisplayName("R2 percent 100 on an odd bill returns the bill unchanged")
    void r2_percentHundred_oddBill() {
        assertEquals(1237, calc.tipCents(1237, 100));
    }

    @Test
    @DisplayName("R2 percent 99 with rounding (.01 rounds down)")
    void r2_percentNinetyNine_withRounding() {
        // 101 * 99 = 9999 -> 99.99 -> 100
        assertEquals(100, calc.tipCents(101, 99));
    }

    // ---------------------------------------------------------------
    // R3 - percent < 0 or > 100 throws IllegalArgumentException
    // ---------------------------------------------------------------

    @Test
    @DisplayName("R3 percent -1 (one step below lower boundary) throws")
    void r3_percentMinusOne_throws() {
        assertThrows(IllegalArgumentException.class, () -> calc.tipCents(1000, -1));
    }

    @Test
    @DisplayName("R3 percent 101 (one step above upper boundary) throws")
    void r3_percentOneHundredOne_throws() {
        assertThrows(IllegalArgumentException.class, () -> calc.tipCents(1000, 101));
    }

    @ParameterizedTest(name = "R3 percent {0} throws")
    @ValueSource(ints = {-1, -2, -50, -100, Integer.MIN_VALUE, 101, 150, 200, 1000, Integer.MAX_VALUE})
    void r3_percentOutOfRange_throws(int percent) {
        assertThrows(IllegalArgumentException.class, () -> calc.tipCents(1000, percent));
    }

    @Test
    @DisplayName("R3 invalid percent throws even when the bill is 0")
    void r3_invalidPercentWithZeroBill_throws() {
        assertThrows(IllegalArgumentException.class, () -> calc.tipCents(0, 101));
    }

    @Test
    @DisplayName("R3 negative percent throws even when the bill is 0")
    void r3_negativePercentWithZeroBill_throws() {
        assertThrows(IllegalArgumentException.class, () -> calc.tipCents(0, -1));
    }

    // ---------------------------------------------------------------
    // R4 - bill of 0 allowed (tip 0); negative bill throws
    // ---------------------------------------------------------------

    @Test
    @DisplayName("R4 bill of 0 is allowed and gives a tip of 0")
    void r4_zeroBill_returnsZero() {
        assertEquals(0, calc.tipCents(0, 15));
    }

    @Test
    @DisplayName("R4 bill of 0 at 100% gives 0")
    void r4_zeroBillHundredPercent_returnsZero() {
        assertEquals(0, calc.tipCents(0, 100));
    }

    @Test
    @DisplayName("R4 bill of 0 at 0% gives 0")
    void r4_zeroBillZeroPercent_returnsZero() {
        assertEquals(0, calc.tipCents(0, 0));
    }

    @Test
    @DisplayName("R4 bill of 1 cent (one step inside) is valid")
    void r4_oneCentBill_isValid() {
        assertEquals(1, calc.tipCents(1, 100));
    }

    @Test
    @DisplayName("R4 bill of -1 (one step outside) throws")
    void r4_billMinusOne_throws() {
        assertThrows(IllegalArgumentException.class, () -> calc.tipCents(-1, 15));
    }

    @ParameterizedTest(name = "R4 negative bill {0} throws")
    @ValueSource(ints = {-1, -100, -1000, -10_000_000, Integer.MIN_VALUE})
    void r4_negativeBill_throws(int bill) {
        assertThrows(IllegalArgumentException.class, () -> calc.tipCents(bill, 15));
    }

    @Test
    @DisplayName("R4 negative bill throws even with 0 percent")
    void r4_negativeBillZeroPercent_throws() {
        assertThrows(IllegalArgumentException.class, () -> calc.tipCents(-1, 0));
    }

    @Test
    @DisplayName("R3/R4 negative bill and invalid percent together throw")
    void r3r4_bothInvalid_throws() {
        assertThrows(IllegalArgumentException.class, () -> calc.tipCents(-1, 101));
    }

    // ---------------------------------------------------------------
    // R5 - bills up to 10,000,000 cents handled without overflow
    // ---------------------------------------------------------------

    @Test
    @DisplayName("R5 maximum bill at 100% returns the full bill")
    void r5_maxBillHundredPercent() {
        // 10,000,000 * 100 / 100 = 10,000,000
        assertEquals(10_000_000, calc.tipCents(10_000_000, 100));
    }

    @Test
    @DisplayName("R5 maximum bill at 99%")
    void r5_maxBillNinetyNinePercent() {
        // 10,000,000 * 99 / 100 = 9,900,000
        assertEquals(9_900_000, calc.tipCents(10_000_000, 99));
    }

    @Test
    @DisplayName("R5 maximum bill at 15%")
    void r5_maxBillFifteenPercent() {
        // 10,000,000 * 15 / 100 = 1,500,000
        assertEquals(1_500_000, calc.tipCents(10_000_000, 15));
    }

    @Test
    @DisplayName("R5 maximum bill at 0% gives 0")
    void r5_maxBillZeroPercent() {
        assertEquals(0, calc.tipCents(10_000_000, 0));
    }

    @Test
    @DisplayName("R5 maximum bill at 1%")
    void r5_maxBillOnePercent() {
        // 10,000,000 * 1 / 100 = 100,000
        assertEquals(100_000, calc.tipCents(10_000_000, 1));
    }

    @Test
    @DisplayName("R5 large bill with an exact half rounds up (9,999,999 * 50%)")
    void r5_largeBillExactHalf_roundsUp() {
        // 9,999,999 * 50 = 499,999,950 -> 4,999,999.50 -> 5,000,000
        assertEquals(5_000_000, calc.tipCents(9_999_999, 50));
    }

    @Test
    @DisplayName("R5 large bill with .85 fraction rounds up (9,999,999 * 15%)")
    void r5_largeBillFraction85_roundsUp() {
        // 9,999,999 * 15 = 149,999,985 -> 1,499,999.85 -> 1,500,000
        assertEquals(1_500_000, calc.tipCents(9_999_999, 15));
    }

    @Test
    @DisplayName("R5 large bill with .01 fraction rounds down (9,999,999 * 99%)")
    void r5_largeBillFraction01_roundsDown() {
        // 9,999,999 * 99 = 989,999,901 -> 9,899,999.01 -> 9,899,999
        assertEquals(9_899_999, calc.tipCents(9_999_999, 99));
    }

    @Test
    @DisplayName("R5 large bill at 100% returns the bill")
    void r5_largeBillHundredPercent() {
        assertEquals(9_999_999, calc.tipCents(9_999_999, 100));
    }

    // ---------------------------------------------------------------
    // Sequences - rejected calls do not affect later calls
    // ---------------------------------------------------------------

    @Test
    @DisplayName("R1/R3 a valid call after a rejected call still returns the correct value")
    void sequence_validCallAfterRejectedPercent() {
        assertEquals(38, calc.tipCents(250, 15));
        assertThrows(IllegalArgumentException.class, () -> calc.tipCents(250, 101));
        assertEquals(38, calc.tipCents(250, 15));
    }

    @Test
    @DisplayName("R1/R4 a valid call after a rejected negative bill still returns the correct value")
    void sequence_validCallAfterRejectedBill() {
        assertThrows(IllegalArgumentException.class, () -> calc.tipCents(-1, 15));
        assertEquals(150, calc.tipCents(1000, 15));
    }

    @Test
    @DisplayName("R1 repeated calls with different arguments are independent")
    void sequence_repeatedCallsIndependent() {
        assertEquals(38, calc.tipCents(250, 15));
        assertEquals(0, calc.tipCents(0, 50));
        assertEquals(1000, calc.tipCents(1000, 100));
        assertEquals(38, calc.tipCents(250, 15));
    }
}
```
