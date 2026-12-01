Here is a JUnit 5 test class for `BlackjackHandImpl`. I worked out every expected value by hand from the specification (R1 to R5), and I tested only behaviour the specification states.

How the checklist is covered:
- **Requirements:** every test method name starts with the requirement ID it checks (R1 to R5).
- **Examples:** [A, K] = 21, [A, A] = 12 and [A, A, K] = 12 are exact assertions. The unknown ranks "1", "11" and "Z" are tested with `assertThrows`.
- **Boundaries:** totals of exactly 21 (no ace is reduced), 22 (one ace is reduced), and hands that need two or more reductions. I also check the case where a total stays over 21 because every ace has already been reduced or there are no aces. For `isBlackjack`, I test 1, 2 and 3 cards, and two-card totals of 20, 21 and 12.
- **Invalid input:** a null list, a list containing null, and unknown ranks, for both methods.
- **Special values:** an empty list, a single card, and a large hand with all four aces.
- **State:** the class has no stated state. I still check that repeated calls on the same instance give the same results, and that a rejected call does not affect later calls.

```java
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;
import org.junit.jupiter.params.provider.ValueSource;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;
import java.util.List;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

class BlackjackHandTest {

    private BlackjackHand hand;

    @BeforeEach
    void setUp() {
        hand = new BlackjackHandImpl();
    }

    // ------------------------------------------------------------------
    // R1: card values
    // ------------------------------------------------------------------

    @ParameterizedTest(name = "R1: single card {0} has value {1}")
    @CsvSource({
            "2, 2",
            "3, 3",
            "4, 4",
            "5, 5",
            "6, 6",
            "7, 7",
            "8, 8",
            "9, 9",
            "10, 10"
    })
    void r1_numberCardCountsFaceValue(String rank, int expected) {
        assertEquals(expected, hand.handValue(List.of(rank)));
    }

    @ParameterizedTest(name = "R1: face card {0} counts 10")
    @ValueSource(strings = {"J", "Q", "K"})
    void r1_faceCardCountsTen(String rank) {
        assertEquals(10, hand.handValue(List.of(rank)));
    }

    @Test
    void r1_twoNumberCardsAreSummed() {
        assertEquals(12, hand.handValue(List.of("5", "7")));
    }

    @Test
    void r1_mixedNumberAndFaceCardsAreSummed() {
        // 10 + 3 + 4 = 17
        assertEquals(17, hand.handValue(List.of("Q", "3", "4")));
    }

    @Test
    void r1_threeFaceCardsTotalThirty() {
        assertEquals(30, hand.handValue(List.of("J", "Q", "K")));
    }

    @Test
    void r1_hardTotalExactlyTwentyOne() {
        // 10 + 5 + 6 = 21
        assertEquals(21, hand.handValue(List.of("10", "5", "6")));
    }

    @Test
    void r1_hardTotalTwentyTwoWithoutAcesIsNotReduced() {
        // 10 + 10 + 2 = 22, no aces to change
        assertEquals(22, hand.handValue(List.of("K", "Q", "2")));
    }

    // ------------------------------------------------------------------
    // R2: aces
    // ------------------------------------------------------------------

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
    void r2_aceStaysElevenWhenTotalBelowTwentyOne() {
        // 11 + 9 = 20
        assertEquals(20, hand.handValue(List.of("A", "9")));
    }

    @Test
    void r2_aceStaysElevenWhenTotalExactlyTwentyOne() {
        // 11 + 5 + 5 = 21, not over 21, so no change
        assertEquals(21, hand.handValue(List.of("A", "5", "5")));
    }

    @Test
    void r2_aceReducedWhenTotalWouldBeTwentyTwo() {
        // 11 + 5 + 6 = 22 -> 1 + 5 + 6 = 12
        assertEquals(12, hand.handValue(List.of("A", "5", "6")));
    }

    @Test
    void r2_aceAfterTwoFaceCardsReducedToTwentyOne() {
        // 10 + 10 + 11 = 31 -> 21
        assertEquals(21, hand.handValue(List.of("K", "Q", "A")));
    }

    @Test
    void r2_aceOrderDoesNotMatter() {
        assertEquals(21, hand.handValue(List.of("K", "A")));
    }

    @Test
    void r2_onlyOneOfTwoAcesReducedWhenThatReachesTwentyOne() {
        // 11 + 11 + 9 = 31 -> 21 (stop, not over 21)
        assertEquals(21, hand.handValue(List.of("A", "A", "9")));
    }

    @Test
    void r2_oneOfTwoAcesReducedWithMiddleCard() {
        // 11 + 9 + 11 = 31 -> 21
        assertEquals(21, hand.handValue(List.of("A", "9", "A")));
    }

    @Test
    void r2_bothAcesReducedWhenStillOverAfterFirst() {
        // 11 + 11 + 10 = 32 -> 22 -> 12
        assertEquals(12, hand.handValue(List.of("A", "A", "10")));
    }

    @Test
    void r2_threeAcesIsThirteen() {
        // 33 -> 23 -> 13
        assertEquals(13, hand.handValue(List.of("A", "A", "A")));
    }

    @Test
    void r2_fourAcesIsFourteen() {
        // 44 -> 34 -> 24 -> 14
        assertEquals(14, hand.handValue(List.of("A", "A", "A", "A")));
    }

    @Test
    void r2_fourAcesAndSevenIsTwentyOne() {
        // 44 + 7 = 51 -> 41 -> 31 -> 21
        assertEquals(21, hand.handValue(List.of("A", "A", "A", "A", "7")));
    }

    @Test
    void r2_eachAceReducedOnlyOnceSoTotalCanStayOver21() {
        // 11 + 10 + 10 + 5 = 36 -> 26, no more aces to reduce
        assertEquals(26, hand.handValue(List.of("A", "K", "Q", "5")));
    }

    @Test
    void r2_allAcesReducedAndStillOver21() {
        // 11 + 11 + 10 + 10 = 42 -> 32 -> 22, both aces used
        assertEquals(22, hand.handValue(List.of("A", "A", "K", "Q")));
    }

    @Test
    void r2_largeHandWithAllAcesAndManyCards() {
        // aces as 1: 4; plus 2+3+4+5 = 14; total 18
        // with one ace as 11: 28 > 21, so all aces count 1 -> 18
        assertEquals(18, hand.handValue(List.of("A", "2", "A", "3", "A", "4", "A", "5")));
    }

    // ------------------------------------------------------------------
    // R3: empty list
    // ------------------------------------------------------------------

    @Test
    void r3_emptyListHasValueZero() {
        assertEquals(0, hand.handValue(Collections.emptyList()));
    }

    @Test
    void r3_emptyMutableListHasValueZero() {
        assertEquals(0, hand.handValue(new ArrayList<>()));
    }

    // ------------------------------------------------------------------
    // R4: isBlackjack
    // ------------------------------------------------------------------

    @Test
    void r4_aceKingIsBlackjack() {
        assertTrue(hand.isBlackjack(List.of("A", "K")));
    }

    @Test
    void r4_tenAceIsBlackjack() {
        assertTrue(hand.isBlackjack(List.of("10", "A")));
    }

    @ParameterizedTest(name = "R4: A + {0} is blackjack")
    @ValueSource(strings = {"10", "J", "Q", "K"})
    void r4_aceWithAnyTenValueCardIsBlackjack(String tenCard) {
        assertTrue(hand.isBlackjack(List.of("A", tenCard)));
    }

    @Test
    void r4_twoCardsTotalTwentyIsNotBlackjack() {
        assertFalse(hand.isBlackjack(List.of("K", "Q")));
    }

    @Test
    void r4_twoCardsSoftTwentyIsNotBlackjack() {
        assertFalse(hand.isBlackjack(List.of("A", "9")));
    }

    @Test
    void r4_twoAcesIsNotBlackjack() {
        assertFalse(hand.isBlackjack(List.of("A", "A")));
    }

    @Test
    void r4_threeCardTwentyOneIsNotBlackjack() {
        assertFalse(hand.isBlackjack(List.of("A", "5", "5")));
    }

    @Test
    void r4_threeCardTwentyOneAfterAceReductionIsNotBlackjack() {
        assertFalse(hand.isBlackjack(List.of("K", "Q", "A")));
    }

    @Test
    void r4_threeSevensIsNotBlackjack() {
        assertFalse(hand.isBlackjack(List.of("7", "7", "7")));
    }

    @Test
    void r4_singleAceIsNotBlackjack() {
        assertFalse(hand.isBlackjack(List.of("A")));
    }

    @Test
    void r4_emptyHandIsNotBlackjack() {
        assertFalse(hand.isBlackjack(Collections.emptyList()));
    }

    @Test
    void r4_fourCardHandIsNotBlackjack() {
        // value 21 (11+5+3+2) but four cards
        assertFalse(hand.isBlackjack(List.of("A", "5", "3", "2")));
    }

    // ------------------------------------------------------------------
    // R5: invalid input for handValue
    // ------------------------------------------------------------------

    @Test
    void r5_handValueNullListThrows() {
        assertThrows(IllegalArgumentException.class, () -> hand.handValue(null));
    }

    @Test
    void r5_handValueListContainingNullThrows() {
        List<String> cards = Arrays.asList("A", null);
        assertThrows(IllegalArgumentException.class, () -> hand.handValue(cards));
    }

    @Test
    void r5_handValueListWithOnlyNullThrows() {
        List<String> cards = Arrays.asList((String) null);
        assertThrows(IllegalArgumentException.class, () -> hand.handValue(cards));
    }

    @ParameterizedTest(name = "R5: handValue rejects unknown rank \"{0}\"")
    @ValueSource(strings = {"1", "11", "Z", "0", "", "a", "k", "Ace", "1O"})
    void r5_handValueUnknownRankThrows(String rank) {
        assertThrows(IllegalArgumentException.class, () -> hand.handValue(List.of(rank)));
    }

    @Test
    void r5_handValueUnknownRankAmongValidCardsThrows() {
        assertThrows(IllegalArgumentException.class, () -> hand.handValue(List.of("A", "K", "Z")));
    }

    @Test
    void r5_handValueRankElevenAfterValidCardThrows() {
        assertThrows(IllegalArgumentException.class, () -> hand.handValue(List.of("5", "11")));
    }

    // ------------------------------------------------------------------
    // R5: invalid input for isBlackjack
    // ------------------------------------------------------------------

    @Test
    void r5_isBlackjackNullListThrows() {
        assertThrows(IllegalArgumentException.class, () -> hand.isBlackjack(null));
    }

    @Test
    void r5_isBlackjackListContainingNullThrows() {
        List<String> cards = Arrays.asList("A", null);
        assertThrows(IllegalArgumentException.class, () -> hand.isBlackjack(cards));
    }

    @ParameterizedTest(name = "R5: isBlackjack rejects unknown rank \"{0}\"")
    @ValueSource(strings = {"1", "11", "Z"})
    void r5_isBlackjackUnknownRankThrows(String rank) {
        assertThrows(IllegalArgumentException.class, () -> hand.isBlackjack(List.of("A", rank)));
    }

    @Test
    void r5_isBlackjackThreeCardsWithUnknownRankThrows() {
        assertThrows(IllegalArgumentException.class, () -> hand.isBlackjack(List.of("A", "K", "Z")));
    }

    // ------------------------------------------------------------------
    // Sequences of calls on one instance
    // ------------------------------------------------------------------

    @Test
    @DisplayName("R2/R4: repeated calls on the same instance give consistent results")
    void sequence_repeatedCallsAreConsistent() {
        assertEquals(21, hand.handValue(List.of("A", "K")));
        assertTrue(hand.isBlackjack(List.of("A", "K")));
        assertEquals(12, hand.handValue(List.of("A", "A")));
        assertFalse(hand.isBlackjack(List.of("A", "A")));
        assertEquals(21, hand.handValue(List.of("A", "K")));
        assertTrue(hand.isBlackjack(List.of("A", "K")));
    }

    @Test
    @DisplayName("R5: a rejected call does not affect later valid calls")
    void sequence_rejectedCallDoesNotAffectLaterCalls() {
        assertEquals(20, hand.handValue(List.of("K", "Q")));
        assertThrows(IllegalArgumentException.class, () -> hand.handValue(List.of("Z")));
        assertEquals(20, hand.handValue(List.of("K", "Q")));
        assertThrows(IllegalArgumentException.class, () -> hand.isBlackjack(null));
        assertTrue(hand.isBlackjack(List.of("Q", "A")));
        assertEquals(0, hand.handValue(List.of()));
    }
}
```

**Assumptions I made:**
- R1 lists the exact valid strings, so I treat lowercase ranks ("a", "k"), the empty string, "0", "Ace" and "1O" as unknown ranks. All of these are expected to throw `IllegalArgumentException`.
- For the lists that include a null element, I use `Arrays.asList`, because `List.of` itself throws `NullPointerException` on null elements before the method is ever called.
