Here is a JUnit 5 test suite for `PourCostCalculatorImpl`, covering each requirement (R1–R4), including rounding boundaries, the multiply-before-divide rule and argument validation.

```java
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Nested;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

class PourCostCalculatorTest {

    private PourCostCalculator calculator;

    @BeforeEach
    void setUp() {
        calculator = new PourCostCalculatorImpl();
    }

    @Nested
    @DisplayName("R1 - cost calculation and rounding")
    class Calculation {

        @Test
        @DisplayName("Spec example: (3499, 750, 45) -> 209.94 -> 210")
        void specExample() {
            assertEquals(210, calculator.costPerPourCents(3499, 750, 45));
        }

        @Test
        @DisplayName("Exact division needs no rounding")
        void exactDivision() {
            assertEquals(100, calculator.costPerPourCents(2000, 1000, 50));
            assertEquals(60, calculator.costPerPourCents(1000, 750, 45));
        }

        @ParameterizedTest(name = "({0}, {1}, {2}) -> {3}")
        @CsvSource({
                // fraction above .5 rounds up
                "3499, 750, 30, 140",   // 139.96
                "2999, 700, 30, 129",   // 128.528...
                "6, 10, 1, 1",          // 0.6
                // fraction below .5 rounds down
                "4, 10, 1, 0",          // 0.4
                "1, 1000, 1, 0",        // 0.001
                "1000, 3, 1, 333",      // 333.33...
                "2000, 3, 1, 667"       // 666.66...
        })
        void roundsToNearestCent(int cost, int bottleMl, int pourMl, int expected) {
            assertEquals(expected, calculator.costPerPourCents(cost, bottleMl, pourMl));
        }

        @ParameterizedTest(name = "exact half ({0}, {1}, {2}) -> {3}")
        @CsvSource({
                "1, 2, 1, 1",           // 0.5
                "5, 10, 1, 1",          // 0.5
                "3, 4, 2, 2",           // 1.5
                "1001, 2, 1, 501",      // 500.5
                "2500, 1000, 43, 108"   // 107.5
        })
        void exactHalvesRoundUp(int cost, int bottleMl, int pourMl, int expected) {
            assertEquals(expected, calculator.costPerPourCents(cost, bottleMl, pourMl));
        }

        @Test
        @DisplayName("Multiplies before dividing (cost / bottle first would give 45)")
        void doesNotDivideCostBeforeMultiplying() {
            // 1000 / 750 = 1 in integer math, * 45 = 45 (wrong). Correct: 45000 / 750 = 60
            assertEquals(60, calculator.costPerPourCents(1000, 750, 45));
        }

        @Test
        @DisplayName("Multiplies before dividing (pour / bottle first would give 0)")
        void doesNotDividePourBeforeMultiplying() {
            // 45 / 750 = 0 in integer math (wrong). Correct: 3499 * 45 / 750 = 209.94 -> 210
            assertEquals(210, calculator.costPerPourCents(3499, 750, 45));
            assertEquals(500, calculator.costPerPourCents(1000, 2, 1));
        }

        @Test
        @DisplayName("Intermediate product larger than int range does not lose precision")
        void largeIntermediateProduct() {
            // 2_000_000 * 1500 = 3_000_000_000 exceeds Integer.MAX_VALUE
            assertEquals(1_500_000, calculator.costPerPourCents(2_000_000, 2000, 1500));
        }

        @Test
        @DisplayName("Minimum valid inputs")
        void minimumValidInputs() {
            assertEquals(1, calculator.costPerPourCents(1, 1, 1));
        }
    }

    @Nested
    @DisplayName("R2 - whole-bottle pour")
    class WholeBottle {

        @ParameterizedTest(name = "({0}, {1}, {1}) -> {0}")
        @CsvSource({
                "3499, 750",
                "1, 1",
                "2500, 1000",
                "1, 1750",
                "99999, 3"
        })
        void pourEqualToBottleReturnsBottleCost(int cost, int bottleMl) {
            assertEquals(cost, calculator.costPerPourCents(cost, bottleMl, bottleMl));
        }
    }

    @Nested
    @DisplayName("R3 - all arguments must be positive")
    class NonPositiveArguments {

        @ParameterizedTest(name = "({0}, {1}, {2}) throws")
        @CsvSource({
                // bottleCostCents
                "0, 750, 45",
                "-1, 750, 45",
                "-3499, 750, 45",
                "-2147483648, 750, 45",
                // bottleMl
                "3499, 0, 45",
                "3499, -1, 45",
                "3499, -750, 45",
                // pourMl
                "3499, 750, 0",
                "3499, 750, -1",
                "3499, 750, -45",
                // several at once
                "0, 0, 0",
                "-1, -1, -1"
        })
        void throwsForNonPositiveArgument(int cost, int bottleMl, int pourMl) {
            assertThrows(IllegalArgumentException.class,
                    () -> calculator.costPerPourCents(cost, bottleMl, pourMl));
        }
    }

    @Nested
    @DisplayName("R4 - pour larger than bottle")
    class PourLargerThanBottle {

        @ParameterizedTest(name = "({0}, {1}, {2}) throws")
        @CsvSource({
                "3499, 750, 751",
                "3499, 750, 1500",
                "1, 1, 2",
                "1000, 30, 45"
        })
        void throwsWhenPourExceedsBottle(int cost, int bottleMl, int pourMl) {
            assertThrows(IllegalArgumentException.class,
                    () -> calculator.costPerPourCents(cost, bottleMl, pourMl));
        }

        @Test
        @DisplayName("Pour one ml under the bottle size is allowed")
        void pourJustBelowBottleIsAllowed() {
            // 750 * 749 / 750 = 749
            assertEquals(749, calculator.costPerPourCents(750, 750, 749));
        }
    }
}
```

Notes:
- Every expected value was worked out by hand with exact arithmetic, for example 3499 x 45 / 750 = 209.94 -> 210, and 2500 x 43 / 1000 = 107.5 -> 108.
- The two "multiply before divide" tests catch the integer-division shortcuts `cost / bottle * pour` and `pour / bottle * cost`.
- `largeIntermediateProduct` checks that `cost * pour` is done without overflowing `int` (for example by using `long`), which I read as part of "must not lose precision". If your reference implementation is meant to use plain `int` math, drop that test.
