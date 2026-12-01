Here is a JUnit 5 test suite for `BlackjackPayoutImpl`. It covers each requirement (R1 to R5), including the rounding edge cases for odd and small bets, boundary values for the bet, and the error paths.

```java
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Nested;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;
import org.junit.jupiter.params.provider.EnumSource;
import org.junit.jupiter.params.provider.ValueSource;

import static org.junit.jupiter.api.Assertions.*;

class BlackjackPayoutTest {

    private BlackjackPayout payout;

    @BeforeEach
    void setUp() {
        payout = new BlackjackPayoutImpl();
    }

    // ---------------------------------------------------------------
    // R1: BLACKJACK pays 3:2, rounded DOWN to the cent
    // ---------------------------------------------------------------
    @Nested
    @DisplayName("R1 - BLACKJACK pays 3:2 rounded down")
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
                "2500, 3750"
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
                "1001, 1501"
        })
        @DisplayName("Odd bets round down (half cent dropped)")
        void oddBetsRoundDown(int bet, int expected) {
            assertEquals(expected, payout.netResultCents(bet, Outcome.BLACKJACK));
        }

        @Test
        @DisplayName("Minimum bet 1 -> 1 (1.5 rounded down)")
        void minimumBet() {
            assertEquals(1, payout.netResultCents(1, Outcome.BLACKJACK));
        }

        @Test
        @DisplayName("Result is positive (player gains)")
        void resultIsPositive() {
            assertTrue(payout.netResultCents(25, Outcome.BLACKJACK) > 0);
        }

        @Test
        @DisplayName("Large bet without overflow in intermediate calculation")
        void largeBetNoOverflow() {
            // 1,000,000,000 * 1.5 = 1,500,000,000 fits in int,
            // but bet * 3 = 3,000,000,000 would overflow if computed naively in int.
            assertEquals(1_500_000_000, payout.netResultCents(1_000_000_000, Outcome.BLACKJACK));
        }

        @Test
        @DisplayName("Large odd bet rounds down without overflow")
        void largeOddBetNoOverflow() {
            assertEquals(1_500_000_001, payout.netResultCents(1_000_000_001, Outcome.BLACKJACK));
        }
    }

    // ---------------------------------------------------------------
    // R2: WIN +bet, PUSH 0, LOSE -bet
    // ---------------------------------------------------------------
    @Nested
    @DisplayName("R2 - WIN, PUSH, LOSE")
    class SimpleOutcomeTests {

        @ParameterizedTest(name = "WIN bet {0} -> +{0}")
        @ValueSource(ints = {1, 2, 25, 100, 999, 123_456, Integer.MAX_VALUE})
        void winPaysOneToOne(int bet) {
            assertEquals(bet, payout.netResultCents(bet, Outcome.WIN));
        }

        @ParameterizedTest(name = "PUSH bet {0} -> 0")
        @ValueSource(ints = {1, 2, 25, 100, 999, 123_456, Integer.MAX_VALUE})
        void pushReturnsZero(int bet) {
            assertEquals(0, payout.netResultCents(bet, Outcome.PUSH));
        }

        @ParameterizedTest(name = "LOSE bet {0} -> -{0}")
        @ValueSource(ints = {1, 2, 25, 100, 999, 123_456, Integer.MAX_VALUE})
        void loseGivesNegativeBet(int bet) {
            assertEquals(-bet, payout.netResultCents(bet, Outcome.LOSE));
        }

        @Test
        @DisplayName("WIN is not paid like BLACKJACK")
        void winDiffersFromBlackjack() {
            assertEquals(100, payout.netResultCents(100, Outcome.WIN));
            assertNotEquals(payout.netResultCents(100, Outcome.BLACKJACK),
                    payout.netResultCents(100, Outcome.WIN));
        }

        @Test
        @DisplayName("LOSE is a full loss, not a surrender")
        void loseDiffersFromSurrender() {
            assertEquals(-100, payout.netResultCents(100, Outcome.LOSE));
            assertNotEquals(payout.netResultCents(100, Outcome.SURRENDER),
                    payout.netResultCents(100, Outcome.LOSE));
        }
    }

    // ---------------------------------------------------------------
    // R3: SURRENDER loses half; odd bets round the half UP against the player
    // ---------------------------------------------------------------
    @Nested
    @DisplayName("R3 - SURRENDER loses half, rounded up against the player")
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
                "101, -51"
        })
        @DisplayName("Odd bets: half rounded up (larger loss)")
        void oddBetsRoundUpAgainstPlayer(int bet, int expected) {
            assertEquals(expected, payout.netResultCents(bet, Outcome.SURRENDER));
        }

        @Test
        @DisplayName("Minimum bet 1 -> -1 (player loses the full cent)")
        void minimumBet() {
            assertEquals(-1, payout.netResultCents(1, Outcome.SURRENDER));
        }

        @Test
        @DisplayName("Result is negative (player loses)")
        void resultIsNegative() {
            assertTrue(payout.netResultCents(25, Outcome.SURRENDER) < 0);
        }

        @Test
        @DisplayName("Integer.MAX_VALUE (odd) surrenders without overflow")
        void maxValueNoOverflow() {
            // MAX_VALUE = 2,147,483,647 (odd); half rounded up = 1,073,741,824
            assertEquals(-1_073_741_824, payout.netResultCents(Integer.MAX_VALUE, Outcome.SURRENDER));
        }

        @Test
        @DisplayName("Large even bet surrenders exactly half")
        void largeEvenBet() {
            assertEquals(-1_000_000_000, payout.netResultCents(2_000_000_000, Outcome.SURRENDER));
        }
    }

    // ---------------------------------------------------------------
    // R4: bet of 0 or negative -> IllegalArgumentException
    // ---------------------------------------------------------------
    @Nested
    @DisplayName("R4 - invalid bet")
    class InvalidBetTests {

        @ParameterizedTest(name = "bet {0} with every outcome throws")
        @ValueSource(ints = {0, -1, -2, -25, -100, Integer.MIN_VALUE})
        void nonPositiveBetThrowsForAllOutcomes(int bet) {
            for (Outcome outcome : Outcome.values()) {
                assertThrows(IllegalArgumentException.class,
                        () -> payout.netResultCents(bet, outcome),
                        "Expected IllegalArgumentException for bet " + bet + " and " + outcome);
            }
        }

        @ParameterizedTest(name = "bet 0 with {0} throws")
        @EnumSource(Outcome.class)
        void zeroBetThrows(Outcome outcome) {
            assertThrows(IllegalArgumentException.class,
                    () -> payout.netResultCents(0, outcome));
        }

        @Test
        @DisplayName("PUSH with zero bet still throws (does not return 0)")
        void pushWithZeroBetThrows() {
            assertThrows(IllegalArgumentException.class,
                    () -> payout.netResultCents(0, Outcome.PUSH));
        }

        @Test
        @DisplayName("Bet of 1 is the smallest valid bet")
        void smallestValidBetAccepted() {
            for (Outcome outcome : Outcome.values()) {
                assertDoesNotThrow(() -> payout.netResultCents(1, outcome));
            }
        }
    }

    // ---------------------------------------------------------------
    // R5: null outcome -> IllegalArgumentException
    // ---------------------------------------------------------------
    @Nested
    @DisplayName("R5 - null outcome")
    class NullOutcomeTests {

        @ParameterizedTest(name = "bet {0} with null outcome throws")
        @ValueSource(ints = {1, 25, 100, Integer.MAX_VALUE})
        void nullOutcomeThrows(int bet) {
            assertThrows(IllegalArgumentException.class,
                    () -> payout.netResultCents(bet, null));
        }

        @Test
        @DisplayName("Null outcome throws IllegalArgumentException, not NullPointerException")
        void nullOutcomeIsNotNpe() {
            Throwable t = assertThrows(Throwable.class,
                    () -> payout.netResultCents(25, null));
            assertInstanceOf(IllegalArgumentException.class, t);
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

    // ---------------------------------------------------------------
    // General behaviour
    // ---------------------------------------------------------------
    @Nested
    @DisplayName("General behaviour")
    class GeneralTests {

        @Test
        @DisplayName("All outcomes for bet 25 give the expected net results")
        void allOutcomesForTwentyFive() {
            assertAll(
                    () -> assertEquals(37, payout.netResultCents(25, Outcome.BLACKJACK)),
                    () -> assertEquals(25, payout.netResultCents(25, Outcome.WIN)),
                    () -> assertEquals(0, payout.netResultCents(25, Outcome.PUSH)),
                    () -> assertEquals(-25, payout.netResultCents(25, Outcome.LOSE)),
                    () -> assertEquals(-13, payout.netResultCents(25, Outcome.SURRENDER))
            );
        }

        @Test
        @DisplayName("Repeated calls are consistent (no hidden state)")
        void repeatedCallsAreConsistent() {
            int first = payout.netResultCents(25, Outcome.BLACKJACK);
            payout.netResultCents(100, Outcome.LOSE);
            payout.netResultCents(7, Outcome.SURRENDER);
            int second = payout.netResultCents(25, Outcome.BLACKJACK);
            assertEquals(first, second);
        }

        @Test
        @DisplayName("Separate instances give the same results")
        void separateInstancesAgree() {
            BlackjackPayout other = new BlackjackPayoutImpl();
            for (Outcome outcome : Outcome.values()) {
                assertEquals(payout.netResultCents(33, outcome),
                        other.netResultCents(33, outcome));
            }
        }

        @Test
        @DisplayName("A failed call does not affect later calls")
        void exceptionDoesNotCorruptState() {
            assertThrows(IllegalArgumentException.class,
                    () -> payout.netResultCents(-1, Outcome.WIN));
            assertThrows(IllegalArgumentException.class,
                    () -> payout.netResultCents(10, null));
            assertEquals(10, payout.netResultCents(10, Outcome.WIN));
        }

        @Test
        @DisplayName("Implementation is a BlackjackPayout")
        void implementsInterface() {
            assertInstanceOf(BlackjackPayout.class, new BlackjackPayoutImpl());
        }
    }
}
```

Notes on what these tests cover:
- **Rounding direction.** For odd bets, BLACKJACK must round down (25 -> 37, 1 -> 1) and SURRENDER must round the half up against the player (25 -> -13, 1 -> -1). This catches implementations that use `Math.round`, plain floating-point casts in the wrong direction, or integer division with the wrong sign.
- **Overflow.** The large-bet BLACKJACK tests (1,000,000,000 and 1,000,000,001) fail if the implementation computes `bet * 3 / 2` in `int`. The spec doesn't say what happens when the 3:2 payout itself goes past `Integer.MAX_VALUE` (bets above about 1.43 billion), so I didn't test that case.
- **Validation.** Zero and negative bets throw for every outcome, PUSH with a bet of 0 is checked separately, and a null outcome must throw `IllegalArgumentException` rather than `NullPointerException`. When both the bet and the outcome are invalid, the test only checks that an `IllegalArgumentException` is thrown, because the spec doesn't say which check runs first.
