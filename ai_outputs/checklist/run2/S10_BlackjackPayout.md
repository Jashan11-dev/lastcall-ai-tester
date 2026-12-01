Here is a JUnit 5 test class for `BlackjackPayoutImpl`. I worked out every expected value by hand from the specification:

- **R1 (BLACKJACK, 3:2, rounded down):** 25 → 37 (37.5 rounded down), 1 → 1 (1.5), 2 → 3, 3 → 4 (4.5), 100 → 150
- **R2:** WIN → +bet, PUSH → 0, LOSE → −bet. These are checked at bet 1 (the smallest valid bet), typical bets, and `Integer.MAX_VALUE`
- **R3 (SURRENDER, half the bet, odd bets rounded up against the player):** 25 → −13, 1 → −1, 2 → −1, 3 → −2, 100 → −50
- **R4:** bet 0, −1 and `Integer.MIN_VALUE` throw `IllegalArgumentException` for every outcome. Bet 1 is the smallest valid bet.
- **R5:** a null outcome throws `IllegalArgumentException`

I left out BLACKJACK with very large bets, because the specification doesn't say what happens when 1.5 × bet is too big for an `int`.

```java
import org.junit.jupiter.api.BeforeEach;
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

    // ---------------- R1: BLACKJACK pays 3:2, rounded down ----------------

    @Test
    void r1_blackjack_specExample_bet25_returns37() {
        assertEquals(37, payout.netResultCents(25, Outcome.BLACKJACK));
    }

    @Test
    void r1_blackjack_evenBet100_returns150() {
        assertEquals(150, payout.netResultCents(100, Outcome.BLACKJACK));
    }

    @Test
    void r1_blackjack_minimumBet1_roundsDownTo1() {
        // 1 * 1.5 = 1.5 -> 1
        assertEquals(1, payout.netResultCents(1, Outcome.BLACKJACK));
    }

    @Test
    void r1_blackjack_bet2_returnsExact3() {
        assertEquals(3, payout.netResultCents(2, Outcome.BLACKJACK));
    }

    @Test
    void r1_blackjack_bet3_roundsDownTo4() {
        // 3 * 1.5 = 4.5 -> 4 (not 5)
        assertEquals(4, payout.netResultCents(3, Outcome.BLACKJACK));
    }

    @ParameterizedTest(name = "R1 BLACKJACK bet {0} -> {1}")
    @CsvSource({
            "1, 1",
            "2, 3",
            "3, 4",
            "4, 6",
            "5, 7",
            "25, 37",
            "99, 148",
            "100, 150",
            "101, 151",
            "1000000, 1500000",
            "1000001, 1500001"
    })
    void r1_blackjack_table(int bet, int expected) {
        assertEquals(expected, payout.netResultCents(bet, Outcome.BLACKJACK));
    }

    // ---------------- R2: WIN, PUSH, LOSE ----------------

    @Test
    void r2_win_bet25_returnsPlus25() {
        assertEquals(25, payout.netResultCents(25, Outcome.WIN));
    }

    @Test
    void r2_win_minimumBet1_returnsPlus1() {
        assertEquals(1, payout.netResultCents(1, Outcome.WIN));
    }

    @Test
    void r2_win_maxIntBet_returnsMaxInt() {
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
    void r2_push_maxIntBet_returnsZero() {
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
    void r2_lose_maxIntBet_returnsMinusMaxInt() {
        assertEquals(-Integer.MAX_VALUE, payout.netResultCents(Integer.MAX_VALUE, Outcome.LOSE));
    }

    @ParameterizedTest(name = "R2 WIN/LOSE/PUSH bet {0}")
    @ValueSource(ints = {1, 2, 3, 50, 99, 100, 12345})
    void r2_winLosePush_variousBets(int bet) {
        assertEquals(bet, payout.netResultCents(bet, Outcome.WIN));
        assertEquals(-bet, payout.netResultCents(bet, Outcome.LOSE));
        assertEquals(0, payout.netResultCents(bet, Outcome.PUSH));
    }

    // ---------------- R3: SURRENDER loses half, odd rounded up against player ----------------

    @Test
    void r3_surrender_specExample_bet25_returnsMinus13() {
        assertEquals(-13, payout.netResultCents(25, Outcome.SURRENDER));
    }

    @Test
    void r3_surrender_evenBet100_returnsMinus50() {
        assertEquals(-50, payout.netResultCents(100, Outcome.SURRENDER));
    }

    @Test
    void r3_surrender_minimumBet1_returnsMinus1() {
        // half of 1 = 0.5, rounded up against player -> loses 1
        assertEquals(-1, payout.netResultCents(1, Outcome.SURRENDER));
    }

    @Test
    void r3_surrender_bet2_returnsMinus1() {
        assertEquals(-1, payout.netResultCents(2, Outcome.SURRENDER));
    }

    @Test
    void r3_surrender_bet3_returnsMinus2() {
        // half of 3 = 1.5, rounded up against player -> loses 2
        assertEquals(-2, payout.netResultCents(3, Outcome.SURRENDER));
    }

    @Test
    void r3_surrender_maxIntBet_returnsMinusHalfRoundedUp() {
        // MAX_VALUE = 2147483647 (odd); half = 1073741823.5 -> loses 1073741824
        assertEquals(-1073741824, payout.netResultCents(Integer.MAX_VALUE, Outcome.SURRENDER));
    }

    @ParameterizedTest(name = "R3 SURRENDER bet {0} -> {1}")
    @CsvSource({
            "1, -1",
            "2, -1",
            "3, -2",
            "4, -2",
            "5, -3",
            "25, -13",
            "26, -13",
            "99, -50",
            "100, -50",
            "101, -51"
    })
    void r3_surrender_table(int bet, int expected) {
        assertEquals(expected, payout.netResultCents(bet, Outcome.SURRENDER));
    }

    // ---------------- R4: bet 0 or negative throws ----------------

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
                () -> payout.netResultCents(Integer.MIN_VALUE, Outcome.LOSE));
    }

    @Test
    void r4_boundary_bet1_isAccepted() {
        assertEquals(1, payout.netResultCents(1, Outcome.WIN));
    }

    @ParameterizedTest(name = "R4 zero bet with {0} throws")
    @EnumSource(Outcome.class)
    void r4_zeroBet_throwsForEveryOutcome(Outcome outcome) {
        assertThrows(IllegalArgumentException.class,
                () -> payout.netResultCents(0, outcome));
    }

    @ParameterizedTest(name = "R4 negative bet with {0} throws")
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

    // ---------------- R5: null outcome throws ----------------

    @Test
    void r5_nullOutcome_throwsIllegalArgumentException() {
        assertThrows(IllegalArgumentException.class,
                () -> payout.netResultCents(25, null));
    }

    @Test
    void r5_nullOutcomeWithMinimumBet_throwsIllegalArgumentException() {
        assertThrows(IllegalArgumentException.class,
                () -> payout.netResultCents(1, null));
    }

    @Test
    void r4r5_zeroBetAndNullOutcome_throwsIllegalArgumentException() {
        assertThrows(IllegalArgumentException.class,
                () -> payout.netResultCents(0, null));
    }

    // ---------------- Statelessness: repeated calls give same result ----------------

    @Test
    void repeatedCalls_afterRejectedCall_stillReturnCorrectResults() {
        assertEquals(37, payout.netResultCents(25, Outcome.BLACKJACK));
        assertThrows(IllegalArgumentException.class,
                () -> payout.netResultCents(0, Outcome.BLACKJACK));
        assertEquals(37, payout.netResultCents(25, Outcome.BLACKJACK));
        assertEquals(-13, payout.netResultCents(25, Outcome.SURRENDER));
    }
}
```
