Below is a JUnit 5 test class for `BlackjackPayoutImpl`. I worked out every expected value by hand from the specification.

**Checklist coverage**
1. **Requirements**: every test name starts with its requirement ID (R1 to R5).
2. **Examples**: BLACKJACK bet 25 → 37 (R1) and SURRENDER bet 25 → −13 (R3) are exact assertions.
3. **Boundaries**: the bet boundary is between 0 (invalid) and 1 (valid). I test −1, 0 and 1, plus `Integer.MIN_VALUE`.
4. **Invalid input**: zero bet, negative bets and null outcome each use `assertThrows(IllegalArgumentException.class, ...)`.
5. **Special values**: bet 1 is the smallest valid bet. Null outcome is covered. The spec gives no maximum bet, so I don't assume overflow behaviour. I use a large bet whose result still fits in an `int`.
6. **Rounding**: I use odd bets (1, 3, 25, 99) where rounding changes the result, and even bets (2, 4, 100) where it doesn't. BLACKJACK rounds down (3 → 4.5 → 4) and SURRENDER rounds the half up against the player (3 → 1.5 → −2).
7. **State**: the class has no state the spec describes. One test checks that repeated calls, and a call made after a rejected call, still give the same correct results.
8. **Specification only**: I don't assume anything the spec doesn't state. For example, I don't test which check runs first when both inputs are invalid beyond "throws IAE", since both rules give the same exception.
9. **One behaviour per test**, with descriptive names.

```java
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;
import org.junit.jupiter.params.provider.EnumSource;
import org.junit.jupiter.params.provider.ValueSource;

class BlackjackPayoutTest {

    private BlackjackPayout payout;

    @BeforeEach
    void setUp() {
        payout = new BlackjackPayoutImpl();
    }

    // ---------------------------------------------------------------
    // R1: BLACKJACK pays 3:2, net = bet * 1.5 rounded DOWN to the cent
    // ---------------------------------------------------------------

    @Test
    void r1_blackjack_specExample_bet25_returns37() {
        // 25 * 1.5 = 37.5 -> rounded down -> 37
        assertEquals(37, payout.netResultCents(25, Outcome.BLACKJACK));
    }

    @Test
    void r1_blackjack_minimumBet1_roundsDownTo1() {
        // 1 * 1.5 = 1.5 -> 1
        assertEquals(1, payout.netResultCents(1, Outcome.BLACKJACK));
    }

    @Test
    void r1_blackjack_evenBet2_exact3() {
        // 2 * 1.5 = 3.0 -> 3
        assertEquals(3, payout.netResultCents(2, Outcome.BLACKJACK));
    }

    @Test
    void r1_blackjack_oddBet3_roundsDownTo4NotUpTo5() {
        // 3 * 1.5 = 4.5 -> 4 (rounding up would give 5)
        assertEquals(4, payout.netResultCents(3, Outcome.BLACKJACK));
    }

    @Test
    void r1_blackjack_evenBet100_exact150() {
        assertEquals(150, payout.netResultCents(100, Outcome.BLACKJACK));
    }

    @Test
    void r1_blackjack_oddBet99_roundsDownTo148() {
        // 99 * 1.5 = 148.5 -> 148
        assertEquals(148, payout.netResultCents(99, Outcome.BLACKJACK));
    }

    @ParameterizedTest(name = "R1 BLACKJACK bet {0} -> {1}")
    @CsvSource({
            "1, 1",
            "2, 3",
            "3, 4",
            "4, 6",
            "5, 7",
            "25, 37",
            "26, 39",
            "1000, 1500",
            "1001, 1501"
    })
    void r1_blackjack_variousBets_netIsFloorOfOneAndAHalfTimesBet(int bet, int expected) {
        assertEquals(expected, payout.netResultCents(bet, Outcome.BLACKJACK));
    }

    @Test
    void r1_blackjack_largeBet_resultFitsInInt() {
        // 1,000,000,000 * 1.5 = 1,500,000,000 (fits in int)
        assertEquals(1_500_000_000, payout.netResultCents(1_000_000_000, Outcome.BLACKJACK));
    }

    @Test
    void r1_blackjack_resultIsPositive() {
        int result = payout.netResultCents(10, Outcome.BLACKJACK);
        assertEquals(15, result);
    }

    // ---------------------------------------------------------------
    // R2: WIN pays 1:1 (+bet), PUSH returns 0, LOSE gives -bet
    // ---------------------------------------------------------------

    @Test
    void r2_win_bet25_returnsPlus25() {
        assertEquals(25, payout.netResultCents(25, Outcome.WIN));
    }

    @Test
    void r2_win_minimumBet1_returnsPlus1() {
        assertEquals(1, payout.netResultCents(1, Outcome.WIN));
    }

    @Test
    void r2_win_largeBet_returnsSameAmount() {
        assertEquals(Integer.MAX_VALUE, payout.netResultCents(Integer.MAX_VALUE, Outcome.WIN));
    }

    @Test
    void r2_push_bet25_returnsZero() {
        assertEquals(0, payout.netResultCents(25, Outcome.PUSH));
    }

    @Test
    void r2_push_minimumBet1_returnsZero() {
        assertEquals(0, payout.netResultCents(1, Outcome.PUSH));
    }

    @Test
    void r2_push_largeBet_returnsZero() {
        assertEquals(0, payout.netResultCents(Integer.MAX_VALUE, Outcome.PUSH));
    }

    @Test
    void r2_lose_bet25_returnsMinus25() {
        assertEquals(-25, payout.netResultCents(25, Outcome.LOSE));
    }

    @Test
    void r2_lose_minimumBet1_returnsMinus1() {
        assertEquals(-1, payout.netResultCents(1, Outcome.LOSE));
    }

    @Test
    void r2_lose_largeBet_returnsNegatedBet() {
        assertEquals(-Integer.MAX_VALUE, payout.netResultCents(Integer.MAX_VALUE, Outcome.LOSE));
    }

    @ParameterizedTest(name = "R2 WIN bet {0} -> +{0}")
    @ValueSource(ints = {1, 2, 3, 99, 100, 12345})
    void r2_win_variousBets_netEqualsBet(int bet) {
        assertEquals(bet, payout.netResultCents(bet, Outcome.WIN));
    }

    @ParameterizedTest(name = "R2 LOSE bet {0} -> -{0}")
    @ValueSource(ints = {1, 2, 3, 99, 100, 12345})
    void r2_lose_variousBets_netEqualsNegativeBet(int bet) {
        assertEquals(-bet, payout.netResultCents(bet, Outcome.LOSE));
    }

    @ParameterizedTest(name = "R2 PUSH bet {0} -> 0")
    @ValueSource(ints = {1, 2, 3, 99, 100, 12345})
    void r2_push_variousBets_netIsZero(int bet) {
        assertEquals(0, payout.netResultCents(bet, Outcome.PUSH));
    }

    // ---------------------------------------------------------------
    // R3: SURRENDER loses half the bet; odd bet -> half rounded UP
    //     against the player (i.e. more negative)
    // ---------------------------------------------------------------

    @Test
    void r3_surrender_specExample_bet25_returnsMinus13() {
        // 25 / 2 = 12.5 -> rounded up -> 13 lost -> -13
        assertEquals(-13, payout.netResultCents(25, Outcome.SURRENDER));
    }

    @Test
    void r3_surrender_minimumBet1_losesWholeCent() {
        // 1 / 2 = 0.5 -> rounded up -> 1 lost -> -1
        assertEquals(-1, payout.netResultCents(1, Outcome.SURRENDER));
    }

    @Test
    void r3_surrender_evenBet2_losesExactly1() {
        assertEquals(-1, payout.netResultCents(2, Outcome.SURRENDER));
    }

    @Test
    void r3_surrender_oddBet3_roundsAgainstPlayerToMinus2() {
        // 3 / 2 = 1.5 -> 2 lost -> -2 (rounding toward player would give -1)
        assertEquals(-2, payout.netResultCents(3, Outcome.SURRENDER));
    }

    @Test
    void r3_surrender_evenBet100_losesExactly50() {
        assertEquals(-50, payout.netResultCents(100, Outcome.SURRENDER));
    }

    @Test
    void r3_surrender_oddBet99_roundsAgainstPlayerToMinus50() {
        // 99 / 2 = 49.5 -> 50 lost -> -50
        assertEquals(-50, payout.netResultCents(99, Outcome.SURRENDER));
    }

    @ParameterizedTest(name = "R3 SURRENDER bet {0} -> {1}")
    @CsvSource({
            "1, -1",
            "2, -1",
            "3, -2",
            "4, -2",
            "5, -3",
            "24, -12",
            "25, -13",
            "26, -13",
            "1000, -500",
            "1001, -501"
    })
    void r3_surrender_variousBets_losesCeilingOfHalfBet(int bet, int expected) {
        assertEquals(expected, payout.netResultCents(bet, Outcome.SURRENDER));
    }

    @Test
    void r3_surrender_maxIntBet_losesCeilingOfHalf() {
        // 2147483647 / 2 = 1073741823.5 -> 1073741824 lost
        assertEquals(-1_073_741_824, payout.netResultCents(Integer.MAX_VALUE, Outcome.SURRENDER));
    }

    // ---------------------------------------------------------------
    // R4: betCents of 0 or negative -> IllegalArgumentException
    // ---------------------------------------------------------------

    @Test
    void r4_zeroBet_throwsIllegalArgumentException() {
        assertThrows(IllegalArgumentException.class,
                () -> payout.netResultCents(0, Outcome.WIN));
    }

    @Test
    void r4_negativeOneBet_throwsIllegalArgumentException() {
        assertThrows(IllegalArgumentException.class,
                () -> payout.netResultCents(-1, Outcome.WIN));
    }

    @Test
    void r4_minIntBet_throwsIllegalArgumentException() {
        assertThrows(IllegalArgumentException.class,
                () -> payout.netResultCents(Integer.MIN_VALUE, Outcome.WIN));
    }

    @Test
    void r4_boundary_betOneIsAccepted() {
        // One step inside the valid range
        assertEquals(1, payout.netResultCents(1, Outcome.WIN));
    }

    @ParameterizedTest(name = "R4 zero bet with {0} throws IAE")
    @EnumSource(Outcome.class)
    void r4_zeroBet_throwsForEveryOutcome(Outcome outcome) {
        assertThrows(IllegalArgumentException.class,
                () -> payout.netResultCents(0, outcome));
    }

    @ParameterizedTest(name = "R4 negative bet with {0} throws IAE")
    @EnumSource(Outcome.class)
    void r4_negativeBet_throwsForEveryOutcome(Outcome outcome) {
        assertThrows(IllegalArgumentException.class,
                () -> payout.netResultCents(-25, outcome));
    }

    @Test
    void r4_zeroBetWithPush_throwsEvenThoughNetWouldBeZero() {
        assertThrows(IllegalArgumentException.class,
                () -> payout.netResultCents(0, Outcome.PUSH));
    }

    // ---------------------------------------------------------------
    // R5: null outcome -> IllegalArgumentException
    // ---------------------------------------------------------------

    @Test
    void r5_nullOutcome_validBet_throwsIllegalArgumentException() {
        assertThrows(IllegalArgumentException.class,
                () -> payout.netResultCents(25, null));
    }

    @Test
    void r5_nullOutcome_minimumBet_throwsIllegalArgumentException() {
        assertThrows(IllegalArgumentException.class,
                () -> payout.netResultCents(1, null));
    }

    @Test
    void r4r5_nullOutcomeAndZeroBet_throwsIllegalArgumentException() {
        // Both inputs invalid; both rules require IllegalArgumentException
        assertThrows(IllegalArgumentException.class,
                () -> payout.netResultCents(0, null));
    }

    @Test
    void r4r5_nullOutcomeAndNegativeBet_throwsIllegalArgumentException() {
        assertThrows(IllegalArgumentException.class,
                () -> payout.netResultCents(-1, null));
    }

    // ---------------------------------------------------------------
    // Sequences: no state is described; results must be consistent
    // ---------------------------------------------------------------

    @Test
    void r1r2r3_sameInstance_repeatedCallsGiveSameResults() {
        assertEquals(37, payout.netResultCents(25, Outcome.BLACKJACK));
        assertEquals(37, payout.netResultCents(25, Outcome.BLACKJACK));
        assertEquals(-13, payout.netResultCents(25, Outcome.SURRENDER));
        assertEquals(25, payout.netResultCents(25, Outcome.WIN));
    }

    @Test
    void r4_rejectedCall_doesNotAffectLaterValidCall() {
        assertThrows(IllegalArgumentException.class,
                () -> payout.netResultCents(0, Outcome.WIN));
        assertEquals(-13, payout.netResultCents(25, Outcome.SURRENDER));
    }

    @Test
    void r5_rejectedNullCall_doesNotAffectLaterValidCall() {
        assertThrows(IllegalArgumentException.class,
                () -> payout.netResultCents(25, null));
        assertEquals(37, payout.netResultCents(25, Outcome.BLACKJACK));
    }

    @Test
    void r1r2r3_separateInstances_giveSameResults() {
        BlackjackPayout other = new BlackjackPayoutImpl();
        assertEquals(payout.netResultCents(3, Outcome.BLACKJACK),
                other.netResultCents(3, Outcome.BLACKJACK));
        assertEquals(payout.netResultCents(3, Outcome.SURRENDER),
                other.netResultCents(3, Outcome.SURRENDER));
    }
}
```
