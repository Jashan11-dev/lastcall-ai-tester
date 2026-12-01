Here is a JUnit 5 test class for `BlackjackPayoutImpl`. It covers every requirement (R1–R5), the rounding rules for odd and even bets, the smallest valid bet, large bets near the `int` limit, and the invalid inputs.

```java
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Nested;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;
import org.junit.jupiter.params.provider.EnumSource;
import org.junit.jupiter.params.provider.ValueSource;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

class BlackjackPayoutTest {

    private BlackjackPayout payout;

    @BeforeEach
    void setUp() {
        payout = new BlackjackPayoutImpl();
    }

    @Test
    @DisplayName("Implementation can be used through the BlackjackPayout interface")
    void implementsInterface() {
        BlackjackPayout p = new BlackjackPayoutImpl();
        assertEquals(100, p.netResultCents(100, Outcome.WIN));
    }

    // ---------------------------------------------------------------- R1
    @Nested
    @DisplayName("R1: BLACKJACK pays 3:2, rounded down")
    class BlackjackTests {

        @Test
        @DisplayName("Spec example: bet 25 -> 37")
        void specExample() {
            assertEquals(37, payout.netResultCents(25, Outcome.BLACKJACK));
        }

        @ParameterizedTest(name = "bet {0} -> {1}")
        @CsvSource({
                "2, 3",
                "4, 6",
                "10, 15",
                "100, 150",
                "1000, 1500",
                "5000, 7500"
        })
        @DisplayName("Even bets pay exactly 1.5x")
        void evenBets(int bet, int expected) {
            assertEquals(expected, payout.netResultCents(bet, Outcome.BLACKJACK));
        }

        @ParameterizedTest(name = "bet {0} -> {1}")
        @CsvSource({
                "1, 1",
                "3, 4",
                "5, 7",
                "7, 10",
                "25, 37",
                "99, 148",
                "101, 151",
                "999, 1498"
        })
        @DisplayName("Odd bets round the half cent down")
        void oddBetsRoundDown(int bet, int expected) {
            assertEquals(expected, payout.netResultCents(bet, Outcome.BLACKJACK));
        }

        @Test
        @DisplayName("Result is positive (a gain) for any valid bet")
        void isPositive() {
            assertEquals(1, payout.netResultCents(1, Outcome.BLACKJACK));
        }

        @Test
        @DisplayName("Large bet whose 3:2 payout still fits in an int is computed without overflow")
        void largeBetNoOverflow() {
            // 1_000_000_001 * 1.5 = 1_500_000_001.5 -> 1_500_000_001 (fits in int)
            assertEquals(1_500_000_001, payout.netResultCents(1_000_000_001, Outcome.BLACKJACK));
        }

        @Test
        @DisplayName("Large even bet is computed without overflow")
        void largeEvenBetNoOverflow() {
            assertEquals(1_200_000_000, payout.netResultCents(800_000_000, Outcome.BLACKJACK));
        }
    }

    // ---------------------------------------------------------------- R2
    @Nested
    @DisplayName("R2: WIN, PUSH, LOSE")
    class SimpleOutcomeTests {

        @ParameterizedTest(name = "WIN bet {0} -> +{0}")
        @ValueSource(ints = {1, 2, 25, 99, 100, 12345, Integer.MAX_VALUE})
        @DisplayName("WIN pays 1:1")
        void winPaysEvenMoney(int bet) {
            assertEquals(bet, payout.netResultCents(bet, Outcome.WIN));
        }

        @ParameterizedTest(name = "PUSH bet {0} -> 0")
        @ValueSource(ints = {1, 2, 25, 99, 100, 12345, Integer.MAX_VALUE})
        @DisplayName("PUSH returns net 0")
        void pushIsZero(int bet) {
            assertEquals(0, payout.netResultCents(bet, Outcome.PUSH));
        }

        @ParameterizedTest(name = "LOSE bet {0} -> -{0}")
        @ValueSource(ints = {1, 2, 25, 99, 100, 12345, Integer.MAX_VALUE})
        @DisplayName("LOSE gives net -bet")
        void loseIsNegativeBet(int bet) {
            assertEquals(-bet, payout.netResultCents(bet, Outcome.LOSE));
        }
    }

    // ---------------------------------------------------------------- R3
    @Nested
    @DisplayName("R3: SURRENDER loses half the bet, odd half rounded up against the player")
    class SurrenderTests {

        @Test
        @DisplayName("Spec example: bet 25 -> -13")
        void specExample() {
            assertEquals(-13, payout.netResultCents(25, Outcome.SURRENDER));
        }

        @ParameterizedTest(name = "bet {0} -> {1}")
        @CsvSource({
                "2, -1",
                "4, -2",
                "10, -5",
                "100, -50",
                "1000, -500"
        })
        @DisplayName("Even bets lose exactly half")
        void evenBets(int bet, int expected) {
            assertEquals(expected, payout.netResultCents(bet, Outcome.SURRENDER));
        }

        @ParameterizedTest(name = "bet {0} -> {1}")
        @CsvSource({
                "1, -1",
                "3, -2",
                "5, -3",
                "7, -4",
                "25, -13",
                "99, -50",
                "101, -51",
                "999, -500"
        })
        @DisplayName("Odd bets round the lost half up (more negative)")
        void oddBetsRoundAgainstPlayer(int bet, int expected) {
            assertEquals(expected, payout.netResultCents(bet, Outcome.SURRENDER));
        }

        @Test
        @DisplayName("Largest int bet surrenders without overflow")
        void maxBet() {
            // ceil(2147483647 / 2) = 1073741824
            assertEquals(-1_073_741_824, payout.netResultCents(Integer.MAX_VALUE, Outcome.SURRENDER));
        }

        @Test
        @DisplayName("Large even bet surrenders exactly half")
        void largeEvenBet() {
            assertEquals(-1_073_741_823, payout.netResultCents(Integer.MAX_VALUE - 1, Outcome.SURRENDER));
        }
    }

    // ---------------------------------------------------------------- R4
    @Nested
    @DisplayName("R4: non-positive bet is rejected")
    class InvalidBetTests {

        @ParameterizedTest(name = "bet {0} with {1}")
        @EnumSource(Outcome.class)
        @DisplayName("Bet of 0 throws for every outcome")
        void zeroBetThrows(Outcome outcome) {
            assertThrows(IllegalArgumentException.class,
                    () -> payout.netResultCents(0, outcome));
        }

        @ParameterizedTest(name = "bet -1 with {0}")
        @EnumSource(Outcome.class)
        @DisplayName("Bet of -1 throws for every outcome")
        void minusOneThrows(Outcome outcome) {
            assertThrows(IllegalArgumentException.class,
                    () -> payout.netResultCents(-1, outcome));
        }

        @ParameterizedTest(name = "bet {0}")
        @ValueSource(ints = {-1, -2, -25, -100, -12345, Integer.MIN_VALUE})
        @DisplayName("Negative bets throw")
        void negativeBetsThrow(int bet) {
            assertThrows(IllegalArgumentException.class,
                    () -> payout.netResultCents(bet, Outcome.WIN));
            assertThrows(IllegalArgumentException.class,
                    () -> payout.netResultCents(bet, Outcome.BLACKJACK));
            assertThrows(IllegalArgumentException.class,
                    () -> payout.netResultCents(bet, Outcome.PUSH));
            assertThrows(IllegalArgumentException.class,
                    () -> payout.netResultCents(bet, Outcome.LOSE));
            assertThrows(IllegalArgumentException.class,
                    () -> payout.netResultCents(bet, Outcome.SURRENDER));
        }

        @ParameterizedTest(name = "bet 1 with {0} is valid")
        @EnumSource(Outcome.class)
        @DisplayName("Smallest valid bet (1 cent) is accepted for every outcome")
        void oneCentIsValid(Outcome outcome) {
            int expected;
            switch (outcome) {
                case BLACKJACK: expected = 1; break;
                case WIN: expected = 1; break;
                case PUSH: expected = 0; break;
                case LOSE: expected = -1; break;
                case SURRENDER: expected = -1; break;
                default: throw new AssertionError("Unexpected outcome " + outcome);
            }
            assertEquals(expected, payout.netResultCents(1, outcome));
        }
    }

    // ---------------------------------------------------------------- R5
    @Nested
    @DisplayName("R5: null outcome is rejected")
    class NullOutcomeTests {

        @ParameterizedTest(name = "bet {0} with null outcome")
        @ValueSource(ints = {1, 2, 25, 100, Integer.MAX_VALUE})
        @DisplayName("Null outcome throws IllegalArgumentException")
        void nullOutcomeThrows(int bet) {
            assertThrows(IllegalArgumentException.class,
                    () -> payout.netResultCents(bet, null));
        }

        @Test
        @DisplayName("Null outcome with invalid bet still throws IllegalArgumentException")
        void nullOutcomeAndInvalidBet() {
            assertThrows(IllegalArgumentException.class,
                    () -> payout.netResultCents(0, null));
            assertThrows(IllegalArgumentException.class,
                    () -> payout.netResultCents(-5, null));
        }
    }

    // ---------------------------------------------------------------- general
    @Test
    @DisplayName("Repeated calls on the same instance give consistent results")
    void statelessAcrossCalls() {
        assertEquals(37, payout.netResultCents(25, Outcome.BLACKJACK));
        assertEquals(-13, payout.netResultCents(25, Outcome.SURRENDER));
        assertEquals(37, payout.netResultCents(25, Outcome.BLACKJACK));
        assertEquals(25, payout.netResultCents(25, Outcome.WIN));
        assertEquals(0, payout.netResultCents(25, Outcome.PUSH));
        assertEquals(-25, payout.netResultCents(25, Outcome.LOSE));
    }

    @Test
    @DisplayName("A failed call does not affect later valid calls")
    void exceptionDoesNotCorruptState() {
        assertThrows(IllegalArgumentException.class, () -> payout.netResultCents(0, Outcome.WIN));
        assertThrows(IllegalArgumentException.class, () -> payout.netResultCents(10, null));
        assertEquals(15, payout.netResultCents(10, Outcome.BLACKJACK));
    }
}
```

Notes on the choices:
- **Rounding (R1, R3):** the odd-bet tests check both directions. BLACKJACK rounds the half cent down (bet 1 gives 1, bet 25 gives 37). SURRENDER rounds the lost half up against the player (bet 1 gives -1, bet 25 gives -13).
- **Overflow:** a 3:2 payout on a bet of 1,000,000,001 is 1,500,000,001, which still fits in an `int`. Writing `bet * 3 / 2` in plain `int` math would overflow at that size, so this test catches it. Surrendering `Integer.MAX_VALUE` also checks that rounding up does not use `bet + 1` in a way that overflows.
- **I left out one case on purpose:** a BLACKJACK payout whose result is too big for an `int` (for example, bet = `Integer.MAX_VALUE`). The spec doesn't say what should happen there.
