Here is a JUnit 5 test class for `BlackjackHandImpl`. I worked out every expected value by hand from the specification.

How the checklist maps to the tests:

- **Requirements (R1–R5):** every test method name starts with the requirement it covers.
- **Examples:** [A, K] = 21, [A, A] = 12 and [A, A, K] = 12 are each exact assertions. The unknown ranks "1", "11" and "Z" from R5 are tested for both methods.
- **Boundaries:**
  - Totals at 20, 21 and 22, with and without aces. For example, [A, 5, 5] = 21 keeps the ace at 11, but [A, 5, 6] = 12 goes over 21, so the ace drops to 1.
  - Hand sizes of 1, 2 and 3 for `isBlackjack`.
  - Ranks just outside the valid range: "1", "0", "11".
- **Invalid input:** null list, list containing null, and unknown ranks, all checked with `assertThrows(IllegalArgumentException.class, ...)` for both methods.
- **Special values:**
  - Empty list (value 0, not blackjack) and single cards.
  - Many aces. 11 aces = 21 because ten of them become 1. 12 aces = 12 because every ace becomes 1.
- **Arithmetic:** each ace is reduced only once, and only while the total is over 21. So [A, A, A, A] = 14 and [A, 9, A] = 21.
- **State:** the methods take no stored state, but I check that repeated calls on one instance give the same result, including after a call that threw.

```java
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;
import java.util.List;

import static org.junit.jupiter.api.Assertions.*;

public class BlackjackHandTest {

    private BlackjackHand hand;

    @BeforeEach
    void setUp() {
        hand = new BlackjackHandImpl();
    }

    private static List<String> aces(int n) {
        List<String> list = new ArrayList<>();
        for (int i = 0; i < n; i++) {
            list.add("A");
        }
        return list;
    }

    // ---------------------------------------------------------------
    // R1: valid ranks and their values
    // ---------------------------------------------------------------

    @Test
    void r1_singleTwoCountsTwo() {
        assertEquals(2, hand.handValue(List.of("2")));
    }

    @Test
    void r1_singleTenCountsTen() {
        assertEquals(10, hand.handValue(List.of("10")));
    }

    @ParameterizedTest
    @ValueSource(strings = {"2", "3", "4", "5", "6", "7", "8", "9", "10"})
    void r1_numberCardsCountFaceValue(String rank) {
        assertEquals(Integer.parseInt(rank), hand.handValue(List.of(rank)));
    }

    @ParameterizedTest
    @ValueSource(strings = {"J", "Q", "K"})
    void r1_faceCardsCountTen(String rank) {
        assertEquals(10, hand.handValue(List.of(rank)));
    }

    @Test
    void r1_jackQueenKingSumToThirty() {
        assertEquals(30, hand.handValue(List.of("J", "Q", "K")));
    }

    @Test
    void r1_twoNumberCardsAreSummed() {
        assertEquals(15, hand.handValue(List.of("7", "8")));
    }

    @Test
    void r1_totalOfTwentyWithoutAces() {
        assertEquals(20, hand.handValue(List.of("K", "Q")));
    }

    @Test
    void r1_totalOfTwentyOneWithoutAces() {
        assertEquals(21, hand.handValue(List.of("7", "7", "7")));
    }

    @Test
    void r1_bustTotalTwentyTwoWithoutAcesIsNotReduced() {
        assertEquals(22, hand.handValue(List.of("K", "Q", "2")));
    }

    @Test
    void r1_largeBustTotalWithoutAces() {
        assertEquals(30, hand.handValue(List.of("10", "10", "10")));
    }

    @Test
    void r1_allNumberRanksTogether() {
        // 2+3+4+5+6+7+8+9+10 = 54
        assertEquals(54, hand.handValue(List.of("2", "3", "4", "5", "6", "7", "8", "9", "10")));
    }

    // ---------------------------------------------------------------
    // R2: aces count 11, reduced to 1 one at a time while total > 21
    // ---------------------------------------------------------------

    @Test
    void r2_example_aceKingIsTwentyOne() {
        assertEquals(21, hand.handValue(List.of("A", "K")));
    }

    @Test
    void r2_example_twoAcesIsTwelve() {
        assertEquals(12, hand.handValue(List.of("A", "A")));
    }

    @Test
    void r2_example_aceAceKingIsTwelve() {
        assertEquals(12, hand.handValue(List.of("A", "A", "K")));
    }

    @Test
    void r2_singleAceCountsEleven() {
        assertEquals(11, hand.handValue(List.of("A")));
    }

    @Test
    void r2_aceNineIsTwentyAceStaysEleven() {
        assertEquals(20, hand.handValue(List.of("A", "9")));
    }

    @Test
    void r2_aceTenIsTwentyOne() {
        assertEquals(21, hand.handValue(List.of("A", "10")));
    }

    @Test
    void r2_aceAtElevenWhenTotalExactlyTwentyOne() {
        // 11 + 5 + 5 = 21 -> not over 21, ace stays 11
        assertEquals(21, hand.handValue(List.of("A", "5", "5")));
    }

    @Test
    void r2_aceReducedWhenTotalWouldBeTwentyTwo() {
        // 11 + 5 + 6 = 22 -> over 21, ace becomes 1 -> 12
        assertEquals(12, hand.handValue(List.of("A", "5", "6")));
    }

    @Test
    void r2_aceStaysElevenWhenTotalTwenty() {
        // 11 + 4 + 5 = 20
        assertEquals(20, hand.handValue(List.of("A", "4", "5")));
    }

    @Test
    void r2_aceWithTwoFaceCardsIsTwentyOne() {
        // 10 + 10 + 11 = 31 -> ace becomes 1 -> 21
        assertEquals(21, hand.handValue(List.of("K", "Q", "A")));
    }

    @Test
    void r2_bustRemainsAfterAllAcesReduced() {
        // 10 + 10 + 11 + 2 = 33 -> ace to 1 -> 23, no more aces
        assertEquals(23, hand.handValue(List.of("K", "Q", "A", "2")));
    }

    @Test
    void r2_onlyOneOfTwoAcesReducedWhenEnough() {
        // 11 + 9 + 11 = 31 -> one ace to 1 -> 21, not over 21, stop
        assertEquals(21, hand.handValue(List.of("A", "9", "A")));
    }

    @Test
    void r2_bothAcesReducedWhenNeeded() {
        // 11 + 11 + 10 + 9 = 41 -> 31 -> 21
        assertEquals(21, hand.handValue(List.of("A", "A", "10", "9")));
    }

    @Test
    void r2_bothAcesReducedAndStillBust() {
        // 11 + 11 + 10 + 10 = 42 -> 32 -> 22, no more aces
        assertEquals(22, hand.handValue(List.of("A", "A", "K", "K")));
    }

    @Test
    void r2_threeAcesIsThirteen() {
        // 33 -> 23 -> 13
        assertEquals(13, hand.handValue(aces(3)));
    }

    @Test
    void r2_fourAcesIsFourteen() {
        // 44 -> 34 -> 24 -> 14
        assertEquals(14, hand.handValue(aces(4)));
    }

    @Test
    void r2_threeAcesAndEightIsTwentyOne() {
        // 33 + 8 = 41 -> 31 -> 21
        assertEquals(21, hand.handValue(List.of("A", "A", "A", "8")));
    }

    @Test
    void r2_threeAcesAndNineIsTwelve() {
        // 33 + 9 = 42 -> 32 -> 22 -> 12
        assertEquals(12, hand.handValue(List.of("A", "A", "A", "9")));
    }

    @Test
    void r2_elevenAcesIsTwentyOne() {
        // 121 -> reduce ten aces -> 21
        assertEquals(21, hand.handValue(aces(11)));
    }

    @Test
    void r2_twelveAcesIsTwelve() {
        // 132 -> reduce eleven -> 22 -> reduce twelfth -> 12
        assertEquals(12, hand.handValue(aces(12)));
    }

    @Test
    void r2_aceOrderDoesNotMatter() {
        assertEquals(hand.handValue(List.of("A", "K")), hand.handValue(List.of("K", "A")));
        assertEquals(12, hand.handValue(List.of("K", "A", "A")));
    }

    // ---------------------------------------------------------------
    // R3: empty list has value 0
    // ---------------------------------------------------------------

    @Test
    void r3_emptyListHasValueZero() {
        assertEquals(0, hand.handValue(Collections.emptyList()));
    }

    @Test
    void r3_emptyMutableListHasValueZero() {
        assertEquals(0, hand.handValue(new ArrayList<>()));
    }

    // ---------------------------------------------------------------
    // R4: isBlackjack true only for exactly two cards worth 21
    // ---------------------------------------------------------------

    @Test
    void r4_aceKingIsBlackjack() {
        assertTrue(hand.isBlackjack(List.of("A", "K")));
    }

    @Test
    void r4_kingAceIsBlackjack() {
        assertTrue(hand.isBlackjack(List.of("K", "A")));
    }

    @ParameterizedTest
    @ValueSource(strings = {"10", "J", "Q", "K"})
    void r4_aceWithAnyTenValueCardIsBlackjack(String tenCard) {
        assertTrue(hand.isBlackjack(List.of("A", tenCard)));
        assertTrue(hand.isBlackjack(List.of(tenCard, "A")));
    }

    @Test
    void r4_twoCardsWorthTwentyIsNotBlackjack() {
        assertFalse(hand.isBlackjack(List.of("K", "Q")));
    }

    @Test
    void r4_aceNineWorthTwentyIsNotBlackjack() {
        assertFalse(hand.isBlackjack(List.of("A", "9")));
    }

    @Test
    void r4_twoAcesIsNotBlackjack() {
        assertFalse(hand.isBlackjack(List.of("A", "A")));
    }

    @Test
    void r4_threeCardTwentyOneIsNotBlackjack() {
        assertFalse(hand.isBlackjack(List.of("7", "7", "7")));
    }

    @Test
    void r4_threeCardTwentyOneWithAceIsNotBlackjack() {
        assertFalse(hand.isBlackjack(List.of("A", "5", "5")));
    }

    @Test
    void r4_threeCardTwentyOneAfterAceReductionIsNotBlackjack() {
        assertFalse(hand.isBlackjack(List.of("K", "Q", "A")));
    }

    @Test
    void r4_singleAceIsNotBlackjack() {
        assertFalse(hand.isBlackjack(List.of("A")));
    }

    @Test
    void r4_singleTenIsNotBlackjack() {
        assertFalse(hand.isBlackjack(List.of("10")));
    }

    @Test
    void r4_emptyHandIsNotBlackjack() {
        assertFalse(hand.isBlackjack(Collections.emptyList()));
    }

    @Test
    void r4_twoCardBustIsNotBlackjack() {
        // Two cards cannot exceed 21 except A,A which is 12; check low two-card hand
        assertFalse(hand.isBlackjack(List.of("2", "3")));
    }

    @Test
    void r4_elevenAcesWorthTwentyOneIsNotBlackjack() {
        assertFalse(hand.isBlackjack(aces(11)));
    }

    // ---------------------------------------------------------------
    // R5: invalid input -> IllegalArgumentException (handValue)
    // ---------------------------------------------------------------

    @Test
    void r5_handValueNullListThrows() {
        assertThrows(IllegalArgumentException.class, () -> hand.handValue(null));
    }

    @Test
    void r5_handValueListContainingOnlyNullThrows() {
        assertThrows(IllegalArgumentException.class,
                () -> hand.handValue(Collections.singletonList(null)));
    }

    @Test
    void r5_handValueListContainingNullAmongValidCardsThrows() {
        assertThrows(IllegalArgumentException.class,
                () -> hand.handValue(Arrays.asList("A", null, "K")));
    }

    @Test
    void r5_handValueNullAtEndThrows() {
        assertThrows(IllegalArgumentException.class,
                () -> hand.handValue(Arrays.asList("5", "6", null)));
    }

    @ParameterizedTest
    @ValueSource(strings = {"1", "11", "Z"})
    void r5_handValueExampleUnknownRanksThrow(String rank) {
        assertThrows(IllegalArgumentException.class, () -> hand.handValue(List.of(rank)));
    }

    @ParameterizedTest
    @ValueSource(strings = {"0", "", " ", "a", "k", "Ace", "T", "-2", "12", "1 0"})
    void r5_handValueOtherUnknownRanksThrow(String rank) {
        assertThrows(IllegalArgumentException.class, () -> hand.handValue(List.of(rank)));
    }

    @Test
    void r5_handValueUnknownRankAmongValidCardsThrows() {
        assertThrows(IllegalArgumentException.class,
                () -> hand.handValue(List.of("A", "K", "Z")));
    }

    @Test
    void r5_handValueUnknownRankAtStartThrows() {
        assertThrows(IllegalArgumentException.class,
                () -> hand.handValue(List.of("1", "5")));
    }

    // ---------------------------------------------------------------
    // R5: invalid input -> IllegalArgumentException (isBlackjack)
    // ---------------------------------------------------------------

    @Test
    void r5_isBlackjackNullListThrows() {
        assertThrows(IllegalArgumentException.class, () -> hand.isBlackjack(null));
    }

    @Test
    void r5_isBlackjackTwoCardsWithNullThrows() {
        assertThrows(IllegalArgumentException.class,
                () -> hand.isBlackjack(Arrays.asList("A", null)));
    }

    @Test
    void r5_isBlackjackListContainingOnlyNullThrows() {
        assertThrows(IllegalArgumentException.class,
                () -> hand.isBlackjack(Collections.singletonList(null)));
    }

    @Test
    void r5_isBlackjackThreeCardsWithNullThrows() {
        assertThrows(IllegalArgumentException.class,
                () -> hand.isBlackjack(Arrays.asList("A", "K", null)));
    }

    @ParameterizedTest
    @ValueSource(strings = {"1", "11", "Z"})
    void r5_isBlackjackExampleUnknownRanksWithAceThrow(String rank) {
        assertThrows(IllegalArgumentException.class, () -> hand.isBlackjack(List.of("A", rank)));
    }

    @Test
    void r5_isBlackjackSingleUnknownRankThrows() {
        assertThrows(IllegalArgumentException.class, () -> hand.isBlackjack(List.of("Z")));
    }

    @Test
    void r5_isBlackjackUnknownRankInThreeCardHandThrows() {
        assertThrows(IllegalArgumentException.class,
                () -> hand.isBlackjack(List.of("K", "Q", "1")));
    }

    // ---------------------------------------------------------------
    // Repeated calls / state after rejected call
    // ---------------------------------------------------------------

    @Test
    void repeatedHandValueCallsGiveSameResult() {
        List<String> cards = List.of("A", "A", "K");
        assertEquals(12, hand.handValue(cards));
        assertEquals(12, hand.handValue(cards));
    }

    @Test
    void validCallAfterRejectedCallStillCorrect() {
        assertThrows(IllegalArgumentException.class, () -> hand.handValue(List.of("A", "Z")));
        assertEquals(21, hand.handValue(List.of("A", "K")));
        assertTrue(hand.isBlackjack(List.of("A", "K")));
    }

    @Test
    void previousHandDoesNotAffectNextHand() {
        assertEquals(30, hand.handValue(List.of("K", "Q", "J")));
        assertEquals(11, hand.handValue(List.of("A")));
        assertEquals(0, hand.handValue(Collections.emptyList()));
    }

    @Test
    void handValueDoesNotModifyInputList() {
        List<String> cards = new ArrayList<>(List.of("A", "A", "K"));
        hand.handValue(cards);
        assertEquals(List.of("A", "A", "K"), cards);
    }
}
```

A few notes on assumptions:

- **Lowercase and other spellings:** R1 lists the valid ranks as exact strings, so I treat `"a"`, `"k"`, `"Ace"` and `"T"` as unknown ranks under R5. If your implementation is meant to accept any letter case or other spellings, remove those values from `r5_handValueOtherUnknownRanksThrow`.
- **Input list:** the specification does not say whether the methods may change the list they are given. `handValueDoesNotModifyInputList` assumes they leave it unchanged. Drop that test if it is outside the intended contract.
