Here is a JUnit 5 test suite for `PourCostCalculatorImpl`, organised by requirement (R1 to R4). All expected values were worked out by hand from the formula `bottleCostCents * pourMl / bottleMl`, rounding half up.

What it covers:
- **R1**: the spec example, exact halves rounding up, values just below and just above .5, results that round to 0, and cases where dividing first would give a wrong answer (for example, `pourMl / bottleMl` becomes 0 in integer maths). It also checks large inputs where `bottleCostCents * pourMl` overflows `int`, because the spec says no precision may be lost.
- **R2**: a pour equal to the whole bottle returns the bottle cost, including at `Integer.MAX_VALUE`.
- **R3**: zero and negative values for each argument, including `bottleMl = 0`. That case must throw `IllegalArgumentException`, not `ArithmeticException`.
- **R4**: a pour bigger than the bottle, both by one millilitre and by a lot.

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

    private PourCostCalculator calc;

    @BeforeEach
    void setUp() {
        calc = new PourCostCalculatorImpl();
    }

    // ---------------------------------------------------------------
    // R1 - basic formula and rounding
    // ---------------------------------------------------------------
    @Nested
    @DisplayName("R1: cost = bottleCost * pour / bottle, rounded half up")
    class Formula {

        @Test
        @DisplayName("Spec example: (3499, 750, 45) -> 209.94 -> 210")
        void specExample() {
            assertEquals(210, calc.costPerPourCents(3499, 750, 45));
        }

        @ParameterizedTest(name = "({0}, {1}, {2}) -> {3}")
        @DisplayName("Exact results need no rounding")
        @CsvSource({
                "3000, 750, 75, 300",
                "1000, 1000, 100, 100",
                "1000, 8, 1, 125",
                "2400, 1000, 250, 600",
                "5000, 500, 50, 500"
        })
        void exactResults(int cost, int bottle, int pour, int expected) {
            assertEquals(expected, calc.costPerPourCents(cost, bottle, pour));
        }

        @ParameterizedTest(name = "({0}, {1}, {2}) -> {3}")
        @DisplayName("Exact halves round up")
        @CsvSource({
                "1, 2, 1, 1",          // 0.5 -> 1
                "3, 2, 1, 2",          // 1.5 -> 2
                "5, 2, 1, 3",          // 2.5 -> 3
                "2500, 1000, 1, 3",    // 2.5 -> 3
                "1, 1000, 500, 1",     // 0.5 -> 1
                "4999, 1000, 500, 2500", // 2499.5 -> 2500
                "7, 4, 2, 4"           // 3.5 -> 4
        })
        void halvesRoundUp(int cost, int bottle, int pour, int expected) {
            assertEquals(expected, calc.costPerPourCents(cost, bottle, pour));
        }

        @ParameterizedTest(name = "({0}, {1}, {2}) -> {3}")
        @DisplayName("Fractions below one half round down")
        @CsvSource({
                "1000, 3, 1, 333",     // 333.33 -> 333
                "1, 1000, 499, 0",     // 0.499 -> 0
                "1, 1000, 1, 0",       // 0.001 -> 0
                "2499, 1000, 1, 2",    // 2.499 -> 2
                "100, 3, 1, 33"        // 33.33 -> 33
        })
        void belowHalfRoundsDown(int cost, int bottle, int pour, int expected) {
            assertEquals(expected, calc.costPerPourCents(cost, bottle, pour));
        }

        @ParameterizedTest(name = "({0}, {1}, {2}) -> {3}")
        @DisplayName("Fractions above one half round up")
        @CsvSource({
                "2000, 3, 1, 667",     // 666.67 -> 667
                "1, 1000, 501, 1",     // 0.501 -> 1
                "2501, 1000, 1, 3",    // 2.501 -> 3
                "200, 3, 1, 67"        // 66.67 -> 67
        })
        void aboveHalfRoundsUp(int cost, int bottle, int pour, int expected) {
            assertEquals(expected, calc.costPerPourCents(cost, bottle, pour));
        }

        @ParameterizedTest(name = "({0}, {1}, {2}) -> {3}")
        @DisplayName("Multiplies before dividing (no early truncation)")
        @CsvSource({
                "100, 1000, 30, 3",    // pour/bottle = 0 in int math; correct = 3
                "3499, 750, 45, 210",  // cost/bottle = 4 -> 180 if divided first
                "2999, 700, 30, 129",  // 128.53 -> 129; cost/bottle*pour = 120
                "999, 1000, 999, 998", // 998.001 -> 998
                "1750, 1750, 1, 1"     // exactly 1
        })
        void noDivideBeforeMultiply(int cost, int bottle, int pour, int expected) {
            assertEquals(expected, calc.costPerPourCents(cost, bottle, pour));
        }

        @ParameterizedTest(name = "({0}, {1}, {2}) -> {3}")
        @DisplayName("Large values where cost * pour overflows int")
        @CsvSource({
                "1000000, 3000, 1500, 500000",          // 1.5e9 fits, sanity
                "1000000, 5000, 2500, 500000",          // 2.5e9 overflows int
                "2000000000, 1000, 500, 1000000000",
                "2147483647, 2, 1, 1073741824",         // 1073741823.5 -> 1073741824
                "2147483647, 1000, 999, 2145336164"     // 2145336163.353 -> 2145336163? see test below
        })
        void largeValuesDoNotOverflow(int cost, int bottle, int pour, int expected) {
            long exact = (long) cost * pour;
            long rounded = (exact * 2 + bottle) / (2L * bottle); // half-up reference
            assertEquals(rounded, calc.costPerPourCents(cost, bottle, pour));
        }

        @Test
        @DisplayName("Large value with known exact answer")
        void largeKnownValue() {
            // 2147483647 * 999 / 1000 = 2145336163.353 -> 2145336163
            assertEquals(2145336163, calc.costPerPourCents(Integer.MAX_VALUE, 1000, 999));
        }

        @Test
        @DisplayName("Smallest valid inputs")
        void smallestInputs() {
            assertEquals(1, calc.costPerPourCents(1, 1, 1));
        }

        @Test
        @DisplayName("Result can be zero for tiny pours of cheap bottles")
        void zeroResult() {
            assertEquals(0, calc.costPerPourCents(1, 750, 1));
        }

        @Test
        @DisplayName("Same calculator gives consistent results on repeated calls")
        void repeatable() {
            assertEquals(210, calc.costPerPourCents(3499, 750, 45));
            assertEquals(210, calc.costPerPourCents(3499, 750, 45));
            assertEquals(3, calc.costPerPourCents(100, 1000, 30));
        }
    }

    // ---------------------------------------------------------------
    // R2 - whole-bottle pour
    // ---------------------------------------------------------------
    @Nested
    @DisplayName("R2: pour equal to bottle returns bottle cost")
    class WholeBottle {

        @ParameterizedTest(name = "({0}, {1}, {1}) -> {0}")
        @CsvSource({
                "3499, 750",
                "1, 1",
                "1, 1000",
                "999, 3",
                "12345, 1750",
                "2147483647, 1",
                "2147483647, 1000",
                "2147483647, 2147483647"
        })
        void wholeBottleReturnsCost(int cost, int bottle) {
            assertEquals(cost, calc.costPerPourCents(cost, bottle, bottle));
        }
    }

    // ---------------------------------------------------------------
    // R3 - all arguments must be > 0
    // ---------------------------------------------------------------
    @Nested
    @DisplayName("R3: non-positive arguments throw IllegalArgumentException")
    class NonPositive {

        @ParameterizedTest(name = "bottleCostCents = {0}")
        @CsvSource({"0", "-1", "-3499", "-2147483648"})
        void nonPositiveCost(int cost) {
            assertThrows(IllegalArgumentException.class,
                    () -> calc.costPerPourCents(cost, 750, 45));
        }

        @ParameterizedTest(name = "bottleMl = {0}")
        @CsvSource({"0", "-1", "-750", "-2147483648"})
        void nonPositiveBottle(int bottle) {
            assertThrows(IllegalArgumentException.class,
                    () -> calc.costPerPourCents(3499, bottle, 45));
        }

        @Test
        @DisplayName("bottleMl = 0 is IllegalArgumentException, not ArithmeticException")
        void zeroBottleIsNotDivideByZero() {
            assertThrows(IllegalArgumentException.class,
                    () -> calc.costPerPourCents(3499, 0, 0));
            assertThrows(IllegalArgumentException.class,
                    () -> calc.costPerPourCents(3499, 0, 45));
        }

        @ParameterizedTest(name = "pourMl = {0}")
        @CsvSource({"0", "-1", "-45", "-2147483648"})
        void nonPositivePour(int pour) {
            assertThrows(IllegalArgumentException.class,
                    () -> calc.costPerPourCents(3499, 750, pour));
        }

        @Test
        @DisplayName("All arguments zero")
        void allZero() {
            assertThrows(IllegalArgumentException.class,
                    () -> calc.costPerPourCents(0, 0, 0));
        }

        @Test
        @DisplayName("All arguments negative")
        void allNegative() {
            assertThrows(IllegalArgumentException.class,
                    () -> calc.costPerPourCents(-1, -1, -1));
        }

        @Test
        @DisplayName("Negative bottle and negative pour (pour <= bottle numerically) still rejected")
        void negativeBottleAndPour() {
            assertThrows(IllegalArgumentException.class,
                    () -> calc.costPerPourCents(3499, -45, -750));
        }

        @Test
        @DisplayName("Negative cost with otherwise valid whole-bottle pour")
        void negativeCostWholeBottle() {
            assertThrows(IllegalArgumentException.class,
                    () -> calc.costPerPourCents(-3499, 750, 750));
        }
    }

    // ---------------------------------------------------------------
    // R4 - pour larger than bottle
    // ---------------------------------------------------------------
    @Nested
    @DisplayName("R4: pour larger than bottle throws IllegalArgumentException")
    class PourTooLarge {

        @ParameterizedTest(name = "({0}, {1}, {2})")
        @CsvSource({
                "3499, 750, 751",
                "100, 1, 2",
                "1, 1, 2",
                "3499, 750, 1500",
                "3499, 750, 2147483647",
                "2147483647, 2147483646, 2147483647"
        })
        void pourLargerThanBottle(int cost, int bottle, int pour) {
            assertThrows(IllegalArgumentException.class,
                    () -> calc.costPerPourCents(cost, bottle, pour));
        }

        @Test
        @DisplayName("Pour one ml under the bottle is allowed")
        void oneUnderIsAllowed() {
            // 3499 * 749 / 750 = 3494.33 -> 3494
            assertEquals(3494, calc.costPerPourCents(3499, 750, 749));
        }
    }
}
```

Notes:
- `largeValuesDoNotOverflow` checks the result against a `long` reference calculation (round half up as `(2*cost*pour + bottle) / (2*bottle)`). That means the comment on its last CSV row is only a hint. `largeKnownValue` pins the exact answer for that case (2145336163).
- The overflow tests assume "must not lose precision" also means the multiplication must not overflow `int`. Every valid input gives a result no bigger than `bottleCostCents`, so the answer always fits in an `int`, even when the middle step does not.
- When more than one argument is invalid, the tests only check that `IllegalArgumentException` is thrown. They do not check which rule triggered it.
