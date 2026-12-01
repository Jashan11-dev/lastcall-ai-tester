```java
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.EnumSource;
import org.junit.jupiter.params.provider.ValueSource;

import java.util.HashSet;
import java.util.Set;

import static org.junit.jupiter.api.Assertions.*;

class RoulettePayoutTest {

    private static final int[] REDS = {1, 3, 5, 7, 9, 12, 14, 16, 18, 19, 21, 23, 25, 27, 30, 32, 34, 36};
    private static final Set<Integer> RED_SET = new HashSet<>();
    static {
        for (int r : REDS) RED_SET.add(r);
    }

    private RoulettePayout payout;

    @BeforeEach
    void setUp() {
        payout = new RoulettePayoutImpl();
    }

    // ---------- R1: STRAIGHT ----------

    @Test
    void straightWinPays35To1() {
        assertEquals(3500, payout.netResultCents(BetType.STRAIGHT, 17, 17, 100));
    }

    @Test
    void straightLossLosesBet() {
        assertEquals(-100, payout.netResultCents(BetType.STRAIGHT, 17, 18, 100));
    }

    @Test
    void straightOnZeroWinsWhenZeroComesUp() {
        assertEquals(35 * 250, payout.netResultCents(BetType.STRAIGHT, 0, 0, 250));
    }

    @Test
    void straightOnZeroLosesOnOtherNumber() {
        assertEquals(-250, payout.netResultCents(BetType.STRAIGHT, 0, 1, 250));
    }

    @Test
    void straightOn36Wins() {
        assertEquals(35, payout.netResultCents(BetType.STRAIGHT, 36, 36, 1));
    }

    @Test
    void straightOn36LosesWhenZero() {
        assertEquals(-1, payout.netResultCents(BetType.STRAIGHT, 36, 0, 1));
    }

    @Test
    void straightWinAndLossForEveryNumber() {
        for (int n = 0; n <= 36; n++) {
            assertEquals(35 * 10, payout.netResultCents(BetType.STRAIGHT, n, n, 10), "win on " + n);
            int other = (n + 1) % 37;
            assertEquals(-10, payout.netResultCents(BetType.STRAIGHT, n, other, 10), "loss on " + n);
        }
    }

    @Test
    void straightWithMinimumBet() {
        assertEquals(35, payout.netResultCents(BetType.STRAIGHT, 5, 5, 1));
        assertEquals(-1, payout.netResultCents(BetType.STRAIGHT, 5, 6, 1));
    }

    @ParameterizedTest
    @ValueSource(ints = {-1, 37, -100, 100, Integer.MIN_VALUE, Integer.MAX_VALUE})
    void straightPickedNumberOutOfRangeThrows(int picked) {
        assertThrows(IllegalArgumentException.class,
                () -> payout.netResultCents(BetType.STRAIGHT, picked, 5, 100));
    }

    @ParameterizedTest
    @ValueSource(ints = {-1, 37})
    void straightPickedOutOfRangeThrowsEvenIfWinningMatches(int picked) {
        assertThrows(IllegalArgumentException.class,
                () -> payout.netResultCents(BetType.STRAIGHT, picked, 0, 100));
    }

    @ParameterizedTest
    @EnumSource(value = BetType.class, names = {"RED", "BLACK", "EVEN", "ODD"})
    void pickedNumberIgnoredForOtherBets(BetType type) {
        int expected = payout.netResultCents(type, 0, 7, 100);
        assertEquals(expected, payout.netResultCents(type, -5, 7, 100));
        assertEquals(expected, payout.netResultCents(type, 37, 7, 100));
        assertEquals(expected, payout.netResultCents(type, 999, 7, 100));
        assertEquals(expected, payout.netResultCents(type, Integer.MIN_VALUE, 7, 100));
        assertEquals(expected, payout.netResultCents(type, 7, 7, 100));
    }

    @Test
    void redBetWithPickedNumberMatchingDoesNotPayStraight() {
        // 7 is red: pays 1:1, not 35:1, even though picked == winning
        assertEquals(100, payout.netResultCents(BetType.RED, 7, 7, 100));
    }

    // ---------- R2 / R3: RED and BLACK ----------

    @Test
    void redWinsOnRedNumber() {
        assertEquals(100, payout.netResultCents(BetType.RED, 0, 1, 100));
    }

    @Test
    void redLosesOnBlackNumber() {
        assertEquals(-100, payout.netResultCents(BetType.RED, 0, 2, 100));
    }

    @Test
    void blackWinsOnBlackNumber() {
        assertEquals(100, payout.netResultCents(BetType.BLACK, 0, 2, 100));
    }

    @Test
    void blackLosesOnRedNumber() {
        assertEquals(-100, payout.netResultCents(BetType.BLACK, 0, 1, 100));
    }

    @Test
    void colourMatchesSpecForEveryNonZeroNumber() {
        for (int n = 1; n <= 36; n++) {
            boolean red = RED_SET.contains(n);
            assertEquals(red ? 50 : -50, payout.netResultCents(BetType.RED, 0, n, 50), "RED on " + n);
            assertEquals(red ? -50 : 50, payout.netResultCents(BetType.BLACK, 0, n, 50), "BLACK on " + n);
        }
    }

    @ParameterizedTest
    @ValueSource(ints = {10, 11, 28, 29})
    void tricksyBlackNumbers(int n) {
        // 10, 11, 28, 29 are black (adjacent-parity pairs where colour pattern flips)
        assertEquals(-100, payout.netResultCents(BetType.RED, 0, n, 100));
        assertEquals(100, payout.netResultCents(BetType.BLACK, 0, n, 100));
    }

    @ParameterizedTest
    @ValueSource(ints = {12, 18, 19, 30, 36})
    void tricksyRedNumbers(int n) {
        assertEquals(100, payout.netResultCents(BetType.RED, 0, n, 100));
        assertEquals(-100, payout.netResultCents(BetType.BLACK, 0, n, 100));
    }

    @Test
    void exactlyEighteenRedAndEighteenBlack() {
        int redWins = 0, blackWins = 0;
        for (int n = 1; n <= 36; n++) {
            if (payout.netResultCents(BetType.RED, 0, n, 1) == 1) redWins++;
            if (payout.netResultCents(BetType.BLACK, 0, n, 1) == 1) blackWins++;
        }
        assertEquals(18, redWins);
        assertEquals(18, blackWins);
    }

    // ---------- R3: EVEN and ODD ----------

    @Test
    void evenWinsOnEven() {
        assertEquals(100, payout.netResultCents(BetType.EVEN, 0, 2, 100));
    }

    @Test
    void evenLosesOnOdd() {
        assertEquals(-100, payout.netResultCents(BetType.EVEN, 0, 3, 100));
    }

    @Test
    void oddWinsOnOdd() {
        assertEquals(100, payout.netResultCents(BetType.ODD, 0, 3, 100));
    }

    @Test
    void oddLosesOnEven() {
        assertEquals(-100, payout.netResultCents(BetType.ODD, 0, 2, 100));
    }

    @Test
    void parityForEveryNonZeroNumber() {
        for (int n = 1; n <= 36; n++) {
            boolean even = n % 2 == 0;
            assertEquals(even ? 75 : -75, payout.netResultCents(BetType.EVEN, 0, n, 75), "EVEN on " + n);
            assertEquals(even ? -75 : 75, payout.netResultCents(BetType.ODD, 0, n, 75), "ODD on " + n);
        }
    }

    @Test
    void boundaryNumbersParity() {
        assertEquals(100, payout.netResultCents(BetType.ODD, 0, 1, 100));
        assertEquals(-100, payout.netResultCents(BetType.EVEN, 0, 1, 100));
        assertEquals(100, payout.netResultCents(BetType.EVEN, 0, 36, 100));
        assertEquals(-100, payout.netResultCents(BetType.ODD, 0, 36, 100));
        assertEquals(100, payout.netResultCents(BetType.ODD, 0, 35, 100));
    }

    @Test
    void evenMoneyBetsPayOneToOneNotMore() {
        assertEquals(1, payout.netResultCents(BetType.RED, 0, 1, 1));
        assertEquals(12345, payout.netResultCents(BetType.EVEN, 0, 2, 12345));
        assertEquals(-12345, payout.netResultCents(BetType.ODD, 0, 2, 12345));
    }

    // ---------- R4: zero ----------

    @ParameterizedTest
    @EnumSource(value = BetType.class, names = {"RED", "BLACK", "EVEN", "ODD"})
    void zeroLosesForEvenMoneyBets(BetType type) {
        assertEquals(-100, payout.netResultCents(type, 0, 0, 100));
    }

    @ParameterizedTest
    @EnumSource(value = BetType.class, names = {"RED", "BLACK", "EVEN", "ODD"})
    void zeroLosesRegardlessOfPickedNumber(BetType type) {
        assertEquals(-500, payout.netResultCents(type, 5, 0, 500));
        assertEquals(-500, payout.netResultCents(type, 40, 0, 500));
    }

    @Test
    void zeroIsNotTreatedAsEven() {
        assertEquals(-1, payout.netResultCents(BetType.EVEN, 0, 0, 1));
    }

    // ---------- R5: validation ----------

    @Test
    void nullTypeThrows() {
        assertThrows(IllegalArgumentException.class,
                () -> payout.netResultCents(null, 5, 5, 100));
    }

    @ParameterizedTest
    @EnumSource(BetType.class)
    void winningNumberBelowRangeThrows(BetType type) {
        assertThrows(IllegalArgumentException.class,
                () -> payout.netResultCents(type, 5, -1, 100));
    }

    @ParameterizedTest
    @EnumSource(BetType.class)
    void winningNumberAboveRangeThrows(BetType type) {
        assertThrows(IllegalArgumentException.class,
                () -> payout.netResultCents(type, 5, 37, 100));
    }

    @ParameterizedTest
    @ValueSource(ints = {Integer.MIN_VALUE, -36, 38, 100, Integer.MAX_VALUE})
    void winningNumberFarOutOfRangeThrows(int winning) {
        assertThrows(IllegalArgumentException.class,
                () -> payout.netResultCents(BetType.RED, 0, winning, 100));
    }

    @Test
    void straightWithMatchingOutOfRangeNumbersThrows() {
        assertThrows(IllegalArgumentException.class,
                () -> payout.netResultCents(BetType.STRAIGHT, 37, 37, 100));
    }

    @ParameterizedTest
    @EnumSource(BetType.class)
    void zeroBetThrows(BetType type) {
        assertThrows(IllegalArgumentException.class,
                () -> payout.netResultCents(type, 5, 5, 0));
    }

    @ParameterizedTest
    @EnumSource(BetType.class)
    void negativeBetThrows(BetType type) {
        assertThrows(IllegalArgumentException.class,
                () -> payout.netResultCents(type, 5, 5, -1));
    }

    @Test
    void veryNegativeBetThrows() {
        assertThrows(IllegalArgumentException.class,
                () -> payout.netResultCents(BetType.STRAIGHT, 5, 6, Integer.MIN_VALUE));
        assertThrows(IllegalArgumentException.class,
                () -> payout.netResultCents(BetType.BLACK, 0, 2, -100));
    }

    @Test
    void negativeBetThrowsEvenWhenWinningIsZero() {
        assertThrows(IllegalArgumentException.class,
                () -> payout.netResultCents(BetType.RED, 0, 0, -100));
    }

    @Test
    void validBoundaryInputsDoNotThrow() {
        assertDoesNotThrow(() -> payout.netResultCents(BetType.STRAIGHT, 0, 0, 1));
        assertDoesNotThrow(() -> payout.netResultCents(BetType.STRAIGHT, 36, 36, 1));
        assertDoesNotThrow(() -> payout.netResultCents(BetType.RED, 0, 36, 1));
        assertDoesNotThrow(() -> payout.netResultCents(BetType.ODD, 0, 0, 1));
    }

    @Test
    void largeBetEvenMoney() {
        assertEquals(1_000_000, payout.netResultCents(BetType.RED, 0, 3, 1_000_000));
        assertEquals(-1_000_000, payout.netResultCents(BetType.BLACK, 0, 3, 1_000_000));
    }

    @Test
    @DisplayName("Implementation is usable through the interface and stateless across calls")
    void repeatedCallsAreIndependent() {
        RoulettePayout p = new RoulettePayoutImpl();
        assertEquals(3500, p.netResultCents(BetType.STRAIGHT, 1, 1, 100));
        assertEquals(-100, p.netResultCents(BetType.STRAIGHT, 1, 2, 100));
        assertEquals(3500, p.netResultCents(BetType.STRAIGHT, 1, 1, 100));
    }
}
```
