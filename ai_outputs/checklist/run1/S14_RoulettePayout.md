Here is a JUnit 5 test class for `RoulettePayoutImpl`. Every expected value below comes from working through the specification by hand.

Checklist coverage:
- **Requirements**: every test name or comment carries its requirement ID (R1 to R5).
- **Examples**: the spec has no worked numeric examples. Its stated payout rules (35:1 and 1:1) are turned into exact assertions.
- **Boundaries**: `pickedNumber` and `winningNumber` are tested at 0 and 36 (valid) and at -1 and 37 (invalid). `betCents` is tested at 1 (valid) and at 0 and -1 (invalid).
- **Invalid input**: null type, winning number out of range, picked number out of range for STRAIGHT, and bets that are zero or negative. Each one uses `assertThrows(IllegalArgumentException.class, ...)`.
- **Special values**: 0 as the winning number for every bet type, a straight bet on 0, the smallest bet (1 cent), and a picked number that is ignored for non-STRAIGHT bets even when it is out of range.
- **Rounding**: not applicable, because all the arithmetic is integer multiplication.
- **State**: none in the spec, but one test checks that repeated and interleaved calls give consistent results, including after a rejected call.
- **Overflow**: not tested, because the spec says nothing about it. The largest bet used is 1,000,000 cents, which keeps 35 x bet well within the `int` range.

```java
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.EnumSource;
import org.junit.jupiter.params.provider.ValueSource;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

public class RoulettePayoutTest {

    private static final int[] RED_NUMBERS = {
            1, 3, 5, 7, 9, 12, 14, 16, 18, 19, 21, 23, 25, 27, 30, 32, 34, 36
    };
    private static final int[] BLACK_NUMBERS = {
            2, 4, 6, 8, 10, 11, 13, 15, 17, 20, 22, 24, 26, 28, 29, 31, 33, 35
    };

    private RoulettePayout payout;

    @BeforeEach
    void setUp() {
        payout = new RoulettePayoutImpl();
    }

    // ------------------------------------------------------------------
    // R1 - STRAIGHT bets
    // ------------------------------------------------------------------

    @Test
    @DisplayName("R1: STRAIGHT win pays 35 x bet")
    void r1_straightWin_pays35To1() {
        assertEquals(3500, payout.netResultCents(BetType.STRAIGHT, 17, 17, 100));
    }

    @Test
    @DisplayName("R1: STRAIGHT loss returns -bet")
    void r1_straightLoss_returnsNegativeBet() {
        assertEquals(-100, payout.netResultCents(BetType.STRAIGHT, 17, 18, 100));
    }

    @Test
    @DisplayName("R1: STRAIGHT on 0 wins when 0 comes up")
    void r1_straightOnZero_winsWhenZero() {
        assertEquals(35 * 250, payout.netResultCents(BetType.STRAIGHT, 0, 0, 250));
    }

    @Test
    @DisplayName("R1: STRAIGHT on 0 loses when another number comes up")
    void r1_straightOnZero_losesOnOtherNumber() {
        assertEquals(-250, payout.netResultCents(BetType.STRAIGHT, 0, 1, 250));
    }

    @Test
    @DisplayName("R1: STRAIGHT on 36 (upper boundary) wins when 36 comes up")
    void r1_straightOn36_winsWhen36() {
        assertEquals(35 * 40, payout.netResultCents(BetType.STRAIGHT, 36, 36, 40));
    }

    @Test
    @DisplayName("R1: STRAIGHT on 36 loses when 35 comes up")
    void r1_straightOn36_losesWhen35() {
        assertEquals(-40, payout.netResultCents(BetType.STRAIGHT, 36, 35, 40));
    }

    @Test
    @DisplayName("R1: STRAIGHT win with minimum bet of 1 cent pays 35")
    void r1_straightWin_minimumBet() {
        assertEquals(35, payout.netResultCents(BetType.STRAIGHT, 5, 5, 1));
    }

    @Test
    @DisplayName("R1: STRAIGHT loss with minimum bet of 1 cent returns -1")
    void r1_straightLoss_minimumBet() {
        assertEquals(-1, payout.netResultCents(BetType.STRAIGHT, 5, 6, 1));
    }

    @Test
    @DisplayName("R1: STRAIGHT win with a large bet pays 35 x bet")
    void r1_straightWin_largeBet() {
        assertEquals(35_000_000, payout.netResultCents(BetType.STRAIGHT, 22, 22, 1_000_000));
    }

    @Test
    @DisplayName("R1: STRAIGHT pays for every picked number 0-36 when it matches")
    void r1_straightWin_everyNumber() {
        for (int n = 0; n <= 36; n++) {
            assertEquals(3500, payout.netResultCents(BetType.STRAIGHT, n, n, 100),
                    "STRAIGHT on " + n + " should win");
        }
    }

    @Test
    @DisplayName("R1: STRAIGHT picked number -1 throws IllegalArgumentException")
    void r1_straightPickedMinusOne_throws() {
        assertThrows(IllegalArgumentException.class,
                () -> payout.netResultCents(BetType.STRAIGHT, -1, 5, 100));
    }

    @Test
    @DisplayName("R1: STRAIGHT picked number 37 throws IllegalArgumentException")
    void r1_straightPicked37_throws() {
        assertThrows(IllegalArgumentException.class,
                () -> payout.netResultCents(BetType.STRAIGHT, 37, 5, 100));
    }

    @Test
    @DisplayName("R1: STRAIGHT picked number far out of range throws IllegalArgumentException")
    void r1_straightPickedFarOutOfRange_throws() {
        assertThrows(IllegalArgumentException.class,
                () -> payout.netResultCents(BetType.STRAIGHT, Integer.MIN_VALUE, 5, 100));
        assertThrows(IllegalArgumentException.class,
                () -> payout.netResultCents(BetType.STRAIGHT, Integer.MAX_VALUE, 5, 100));
    }

    @Test
    @DisplayName("R1: STRAIGHT invalid picked number throws even when it equals the winning number")
    void r1_straightPickedInvalid_throwsEvenIfWinningMatches() {
        // winningNumber is also invalid here, so an exception is required either way
        assertThrows(IllegalArgumentException.class,
                () -> payout.netResultCents(BetType.STRAIGHT, 37, 37, 100));
    }

    @ParameterizedTest(name = "R1: picked number {0} is ignored for non-STRAIGHT bets (RED)")
    @ValueSource(ints = {-1, 37, 100, Integer.MIN_VALUE, Integer.MAX_VALUE})
    void r1_pickedNumberIgnored_forRed(int picked) {
        // 1 is red -> RED wins +bet regardless of picked number
        assertEquals(100, payout.netResultCents(BetType.RED, picked, 1, 100));
    }

    @ParameterizedTest(name = "R1: picked number {0} is ignored for non-STRAIGHT bets (BLACK)")
    @ValueSource(ints = {-1, 37, 0, 2})
    void r1_pickedNumberIgnored_forBlack(int picked) {
        // 2 is black -> BLACK wins
        assertEquals(100, payout.netResultCents(BetType.BLACK, picked, 2, 100));
    }

    @ParameterizedTest(name = "R1: picked number {0} is ignored for non-STRAIGHT bets (EVEN)")
    @ValueSource(ints = {-1, 37, 3})
    void r1_pickedNumberIgnored_forEven(int picked) {
        assertEquals(100, payout.netResultCents(BetType.EVEN, picked, 4, 100));
    }

    @ParameterizedTest(name = "R1: picked number {0} is ignored for non-STRAIGHT bets (ODD)")
    @ValueSource(ints = {-1, 37, 4})
    void r1_pickedNumberIgnored_forOdd(int picked) {
        assertEquals(100, payout.netResultCents(BetType.ODD, picked, 3, 100));
    }

    @Test
    @DisplayName("R1: for RED, picked number does not influence a loss either")
    void r1_pickedNumberIgnored_redLoss() {
        // 2 is black -> RED loses; picked 2 must not turn it into a straight-style win
        assertEquals(-100, payout.netResultCents(BetType.RED, 2, 2, 100));
    }

    // ------------------------------------------------------------------
    // R2 - red / black colouring
    // ------------------------------------------------------------------

    @Test
    @DisplayName("R2/R3: RED wins on every red number")
    void r2_redWinsOnEveryRedNumber() {
        for (int n : RED_NUMBERS) {
            assertEquals(100, payout.netResultCents(BetType.RED, 0, n, 100),
                    n + " is red, RED should win");
        }
    }

    @Test
    @DisplayName("R2/R3: RED loses on every black number")
    void r2_redLosesOnEveryBlackNumber() {
        for (int n : BLACK_NUMBERS) {
            assertEquals(-100, payout.netResultCents(BetType.RED, 0, n, 100),
                    n + " is black, RED should lose");
        }
    }

    @Test
    @DisplayName("R2/R3: BLACK wins on every black number")
    void r2_blackWinsOnEveryBlackNumber() {
        for (int n : BLACK_NUMBERS) {
            assertEquals(100, payout.netResultCents(BetType.BLACK, 0, n, 100),
                    n + " is black, BLACK should win");
        }
    }

    @Test
    @DisplayName("R2/R3: BLACK loses on every red number")
    void r2_blackLosesOnEveryRedNumber() {
        for (int n : RED_NUMBERS) {
            assertEquals(-100, payout.netResultCents(BetType.BLACK, 0, n, 100),
                    n + " is red, BLACK should lose");
        }
    }

    @Test
    @DisplayName("R2: tricky colour cases where parity pattern switches (10/11, 18/19, 28/29)")
    void r2_colourPatternSwitchPoints() {
        // 10 black, 11 black, 12 red
        assertEquals(100, payout.netResultCents(BetType.BLACK, 0, 10, 100));
        assertEquals(100, payout.netResultCents(BetType.BLACK, 0, 11, 100));
        assertEquals(100, payout.netResultCents(BetType.RED, 0, 12, 100));
        // 18 red, 19 red, 20 black
        assertEquals(100, payout.netResultCents(BetType.RED, 0, 18, 100));
        assertEquals(100, payout.netResultCents(BetType.RED, 0, 19, 100));
        assertEquals(100, payout.netResultCents(BetType.BLACK, 0, 20, 100));
        // 28 black, 29 black, 30 red
        assertEquals(100, payout.netResultCents(BetType.BLACK, 0, 28, 100));
        assertEquals(100, payout.netResultCents(BetType.BLACK, 0, 29, 100));
        assertEquals(100, payout.netResultCents(BetType.RED, 0, 30, 100));
    }

    @Test
    @DisplayName("R2: 36 (upper boundary) is red")
    void r2_thirtySixIsRed() {
        assertEquals(100, payout.netResultCents(BetType.RED, 0, 36, 100));
        assertEquals(-100, payout.netResultCents(BetType.BLACK, 0, 36, 100));
    }

    @Test
    @DisplayName("R2: 1 (lowest non-zero) is red")
    void r2_oneIsRed() {
        assertEquals(100, payout.netResultCents(BetType.RED, 0, 1, 100));
        assertEquals(-100, payout.netResultCents(BetType.BLACK, 0, 1, 100));
    }

    // ------------------------------------------------------------------
    // R3 - even-money bets
    // ------------------------------------------------------------------

    @Test
    @DisplayName("R3: EVEN wins on every even non-zero number")
    void r3_evenWinsOnEvenNumbers() {
        for (int n = 2; n <= 36; n += 2) {
            assertEquals(100, payout.netResultCents(BetType.EVEN, 0, n, 100),
                    n + " is even, EVEN should win");
        }
    }

    @Test
    @DisplayName("R3: EVEN loses on every odd number")
    void r3_evenLosesOnOddNumbers() {
        for (int n = 1; n <= 35; n += 2) {
            assertEquals(-100, payout.netResultCents(BetType.EVEN, 0, n, 100),
                    n + " is odd, EVEN should lose");
        }
    }

    @Test
    @DisplayName("R3: ODD wins on every odd number")
    void r3_oddWinsOnOddNumbers() {
        for (int n = 1; n <= 35; n += 2) {
            assertEquals(100, payout.netResultCents(BetType.ODD, 0, n, 100),
                    n + " is odd, ODD should win");
        }
    }

    @Test
    @DisplayName("R3: ODD loses on every even non-zero number")
    void r3_oddLosesOnEvenNumbers() {
        for (int n = 2; n <= 36; n += 2) {
            assertEquals(-100, payout.netResultCents(BetType.ODD, 0, n, 100),
                    n + " is even, ODD should lose");
        }
    }

    @Test
    @DisplayName("R3: even-money win pays exactly +bet (1:1), not 2x")
    void r3_evenMoneyWinPaysExactlyBet() {
        assertEquals(737, payout.netResultCents(BetType.RED, 0, 3, 737));
        assertEquals(737, payout.netResultCents(BetType.BLACK, 0, 4, 737));
        assertEquals(737, payout.netResultCents(BetType.EVEN, 0, 4, 737));
        assertEquals(737, payout.netResultCents(BetType.ODD, 0, 3, 737));
    }

    @Test
    @DisplayName("R3: even-money loss returns exactly -bet")
    void r3_evenMoneyLossReturnsNegativeBet() {
        assertEquals(-737, payout.netResultCents(BetType.RED, 0, 4, 737));
        assertEquals(-737, payout.netResultCents(BetType.BLACK, 0, 3, 737));
        assertEquals(-737, payout.netResultCents(BetType.EVEN, 0, 3, 737));
        assertEquals(-737, payout.netResultCents(BetType.ODD, 0, 4, 737));
    }

    @Test
    @DisplayName("R3: even-money with minimum bet 1 cent")
    void r3_evenMoneyMinimumBet() {
        assertEquals(1, payout.netResultCents(BetType.ODD, 0, 1, 1));
        assertEquals(-1, payout.netResultCents(BetType.EVEN, 0, 1, 1));
    }

    @Test
    @DisplayName("R3: colour and parity are independent (red even, black odd)")
    void r3_colourAndParityIndependent() {
        // 12 is red and even
        assertEquals(100, payout.netResultCents(BetType.RED, 0, 12, 100));
        assertEquals(100, payout.netResultCents(BetType.EVEN, 0, 12, 100));
        assertEquals(-100, payout.netResultCents(BetType.ODD, 0, 12, 100));
        // 11 is black and odd
        assertEquals(100, payout.netResultCents(BetType.BLACK, 0, 11, 100));
        assertEquals(100, payout.netResultCents(BetType.ODD, 0, 11, 100));
        assertEquals(-100, payout.netResultCents(BetType.EVEN, 0, 11, 100));
    }

    // ------------------------------------------------------------------
    // R4 - zero
    // ------------------------------------------------------------------

    @Test
    @DisplayName("R4: RED loses on 0")
    void r4_redLosesOnZero() {
        assertEquals(-100, payout.netResultCents(BetType.RED, 0, 0, 100));
    }

    @Test
    @DisplayName("R4: BLACK loses on 0")
    void r4_blackLosesOnZero() {
        assertEquals(-100, payout.netResultCents(BetType.BLACK, 0, 0, 100));
    }

    @Test
    @DisplayName("R4: EVEN loses on 0 (0 is not treated as even)")
    void r4_evenLosesOnZero() {
        assertEquals(-100, payout.netResultCents(BetType.EVEN, 0, 0, 100));
    }

    @Test
    @DisplayName("R4: ODD loses on 0")
    void r4_oddLosesOnZero() {
        assertEquals(-100, payout.netResultCents(BetType.ODD, 0, 0, 100));
    }

    @ParameterizedTest(name = "R4: {0} loses on 0 regardless of picked number")
    @EnumSource(value = BetType.class, names = {"RED", "BLACK", "EVEN", "ODD"})
    void r4_evenMoneyLosesOnZero_anyPicked(BetType type) {
        assertEquals(-500, payout.netResultCents(type, 7, 0, 500));
    }

    // ------------------------------------------------------------------
    // R5 - invalid input
    // ------------------------------------------------------------------

    @Test
    @DisplayName("R5: null type throws IllegalArgumentException")
    void r5_nullType_throws() {
        assertThrows(IllegalArgumentException.class,
                () -> payout.netResultCents(null, 5, 5, 100));
    }

    @ParameterizedTest(name = "R5: winning number {0} out of range throws for {1}")
    @EnumSource(BetType.class)
    void r5_winningMinusOne_throws(BetType type) {
        assertThrows(IllegalArgumentException.class,
                () -> payout.netResultCents(type, 5, -1, 100));
    }

    @ParameterizedTest(name = "R5: winning number 37 throws for {0}")
    @EnumSource(BetType.class)
    void r5_winning37_throws(BetType type) {
        assertThrows(IllegalArgumentException.class,
                () -> payout.netResultCents(type, 5, 37, 100));
    }

    @Test
    @DisplayName("R5: winning number far out of range throws")
    void r5_winningFarOutOfRange_throws() {
        assertThrows(IllegalArgumentException.class,
                () -> payout.netResultCents(BetType.RED, 0, Integer.MIN_VALUE, 100));
        assertThrows(IllegalArgumentException.class,
                () -> payout.netResultCents(BetType.RED, 0, Integer.MAX_VALUE, 100));
    }

    @Test
    @DisplayName("R5: winning numbers 0 and 36 (boundaries) are accepted")
    void r5_winningBoundariesAccepted() {
        assertEquals(-100, payout.netResultCents(BetType.ODD, 0, 0, 100));
        assertEquals(100, payout.netResultCents(BetType.EVEN, 0, 36, 100));
    }

    @ParameterizedTest(name = "R5: zero bet throws for {0}")
    @EnumSource(BetType.class)
    void r5_zeroBet_throws(BetType type) {
        assertThrows(IllegalArgumentException.class,
                () -> payout.netResultCents(type, 5, 5, 0));
    }

    @ParameterizedTest(name = "R5: bet of -1 throws for {0}")
    @EnumSource(BetType.class)
    void r5_negativeOneBet_throws(BetType type) {
        assertThrows(IllegalArgumentException.class,
                () -> payout.netResultCents(type, 5, 5, -1));
    }

    @Test
    @DisplayName("R5: very negative bet throws")
    void r5_veryNegativeBet_throws() {
        assertThrows(IllegalArgumentException.class,
                () -> payout.netResultCents(BetType.RED, 0, 1, Integer.MIN_VALUE));
    }

    @Test
    @DisplayName("R5: bet of 1 cent (boundary) is accepted")
    void r5_betOfOneAccepted() {
        assertEquals(1, payout.netResultCents(BetType.RED, 0, 1, 1));
    }

    @Test
    @DisplayName("R5: invalid bet throws even on a would-be winning STRAIGHT")
    void r5_invalidBetOnWinningStraight_throws() {
        assertThrows(IllegalArgumentException.class,
                () -> payout.netResultCents(BetType.STRAIGHT, 10, 10, 0));
    }

    // ------------------------------------------------------------------
    // Sequences / no hidden state
    // ------------------------------------------------------------------

    @Test
    @DisplayName("R1/R3/R5: repeated and interleaved calls are consistent, including after a rejected call")
    void sequenceOfCalls_consistentResults() {
        assertEquals(3500, payout.netResultCents(BetType.STRAIGHT, 17, 17, 100));
        assertEquals(-100, payout.netResultCents(BetType.RED, 0, 2, 100));
        assertThrows(IllegalArgumentException.class,
                () -> payout.netResultCents(BetType.RED, 0, 37, 100));
        assertEquals(3500, payout.netResultCents(BetType.STRAIGHT, 17, 17, 100));
        assertEquals(100, payout.netResultCents(BetType.RED, 0, 1, 100));
        assertThrows(IllegalArgumentException.class,
                () -> payout.netResultCents(BetType.STRAIGHT, 17, 17, 0));
        assertEquals(-100, payout.netResultCents(BetType.STRAIGHT, 17, 16, 100));
    }
}
```
