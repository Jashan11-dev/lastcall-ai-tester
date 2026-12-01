Here is a JUnit 5 test suite for `BlackjackHandImpl`. Each group of tests matches one requirement in the specification (R1 to R5). It also checks a few edge cases: many aces, busted hands, three-card 21s that are not blackjack, and invalid cards that come after valid ones.

```java
import static org.junit.jupiter.api.Assertions.assertDoesNotThrow;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;
import java.util.List;
import java.util.stream.Stream;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Nested;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.Arguments;
import org.junit.jupiter.params.provider.CsvSource;
import org.junit.jupiter.params.provider.MethodSource;
import org.junit.jupiter.params.provider.ValueSource;

class BlackjackHandTest {

    private BlackjackHand hand;

    @BeforeEach
    void setUp() {
        hand = new BlackjackHandImpl();
    }

    private static List<String> cards(String... ranks) {
        return Arrays.asList(ranks);
    }

    // ------------------------------------------------------------------
    // R1: card values
    // ------------------------------------------------------------------
    @Nested
    @DisplayName("R1 - single card values")
    class CardValues {

        @ParameterizedTest(name = "[{0}] = {1}")
        @CsvSource({
                "2, 2",
                "3, 3",
                "4, 4",
                "5, 5",
                "6, 6",
                "7, 7",
                "8, 8",
                "9, 9",
                "10, 10",
                "J, 10",
                "Q, 10",
                "K, 10",
                "A, 11"
        })
        void singleCardValue(String rank, int expected) {
            assertEquals(expected, hand.handValue(cards(rank)));
        }

        @Test
        void numberCardsAreSummed() {
            assertEquals(2 + 3 + 4, hand.handValue(cards("2", "3", "4")));
            assertEquals(19, hand.handValue(cards("9", "10")));
        }

        @Test
        void faceCardsAllCountTen() {
            assertEquals(20, hand.handValue(cards("J", "Q")));
            assertEquals(20, hand.handValue(cards("K", "10")));
            assertEquals(30, hand.handValue(cards("J", "Q", "K")));
        }

        @Test
        void bustHandWithoutAcesIsNotReduced() {
            assertEquals(25, hand.handValue(cards("K", "Q", "5")));
            assertEquals(22, hand.handValue(cards("10", "2", "K")));
        }

        @Test
        void allTwosAddUp() {
            assertEquals(12, hand.handValue(cards("2", "2", "2", "2", "2", "2")));
        }
    }

    // ------------------------------------------------------------------
    // R2: aces
    // ------------------------------------------------------------------
    @Nested
    @DisplayName("R2 - ace handling")
    class Aces {

        @Test
        void specExampleAceKing() {
            assertEquals(21, hand.handValue(cards("A", "K")));
        }

        @Test
        void specExampleTwoAces() {
            assertEquals(12, hand.handValue(cards("A", "A")));
        }

        @Test
        void specExampleTwoAcesAndKing() {
            assertEquals(12, hand.handValue(cards("A", "A", "K")));
        }

        static Stream<Arguments> aceHands() {
            return Stream.of(
                    Arguments.of(cards("A", "9"), 20),            // soft 20, no reduction needed
                    Arguments.of(cards("A", "10"), 21),
                    Arguments.of(cards("10", "A"), 21),           // order does not matter
                    Arguments.of(cards("A", "5", "7"), 13),       // 23 -> 13
                    Arguments.of(cards("A", "6", "4"), 21),       // exactly 21, stays soft
                    Arguments.of(cards("A", "10", "10"), 21),     // 31 -> 21
                    Arguments.of(cards("A", "A", "9"), 21),       // 31 -> 21 (only one ace reduced)
                    Arguments.of(cards("A", "A", "A"), 13),       // 33 -> 23 -> 13
                    Arguments.of(cards("A", "A", "A", "A"), 14),  // 44 -> ... -> 14
                    Arguments.of(cards("A", "A", "A", "8"), 21),  // 41 -> 31 -> 21
                    Arguments.of(cards("K", "Q", "A"), 21),       // 31 -> 21
                    Arguments.of(cards("K", "Q", "A", "A"), 22),  // every ace reduced, still bust
                    Arguments.of(cards("10", "10", "A", "A"), 22),
                    Arguments.of(cards("9", "8", "A", "A", "A"), 20),
                    Arguments.of(cards("A", "2"), 13),
                    Arguments.of(cards("5", "A", "5"), 21)        // ace in the middle
            );
        }

        @ParameterizedTest(name = "{0} = {1}")
        @MethodSource("aceHands")
        void aceHandValues(List<String> input, int expected) {
            assertEquals(expected, hand.handValue(input));
        }

        @Test
        void elevenAcesIsTwentyOne() {
            List<String> aces = new ArrayList<>(Collections.nCopies(11, "A"));
            // 11 + 10 * 1 = 21
            assertEquals(21, hand.handValue(aces));
        }

        @Test
        void twelveAcesIsTwelveAfterAllReduced() {
            List<String> aces = new ArrayList<>(Collections.nCopies(12, "A"));
            // 132 -> reduce until <= 21: 11 + 11 = 22 is still > 21, so all twelve are reduced: 12
            assertEquals(12, hand.handValue(aces));
        }

        @Test
        void aceNotReducedWhenTotalIsAtMost21() {
            assertEquals(21, hand.handValue(cards("A", "5", "5")));
            assertEquals(17, hand.handValue(cards("A", "6")));
        }
    }

    // ------------------------------------------------------------------
    // R3: empty hand
    // ------------------------------------------------------------------
    @Nested
    @DisplayName("R3 - empty hand")
    class EmptyHand {

        @Test
        void emptyListHasValueZero() {
            assertEquals(0, hand.handValue(new ArrayList<>()));
        }

        @Test
        void immutableEmptyListHasValueZero() {
            assertEquals(0, hand.handValue(Collections.emptyList()));
        }

        @Test
        void emptyListIsNotBlackjack() {
            assertFalse(hand.isBlackjack(new ArrayList<>()));
        }
    }

    // ------------------------------------------------------------------
    // R4: isBlackjack
    // ------------------------------------------------------------------
    @Nested
    @DisplayName("R4 - isBlackjack")
    class IsBlackjack {

        @ParameterizedTest(name = "[{0}, {1}] is blackjack")
        @CsvSource({
                "A, K",
                "K, A",
                "A, Q",
                "Q, A",
                "A, J",
                "J, A",
                "A, 10",
                "10, A"
        })
        void aceWithTenValueCardIsBlackjack(String first, String second) {
            assertTrue(hand.isBlackjack(cards(first, second)));
        }

        static Stream<List<String>> notBlackjackHands() {
            return Stream.of(
                    cards("A"),                    // one card
                    cards("K"),
                    cards("K", "Q"),               // 20
                    cards("10", "10"),
                    cards("A", "A"),               // 12
                    cards("A", "9"),               // 20
                    cards("7", "7", "7"),          // 21 with three cards
                    cards("A", "5", "5"),          // 21 with three cards
                    cards("A", "A", "9"),          // 21 with three cards
                    cards("A", "10", "10"),        // 21 with three cards after reduction
                    cards("K", "Q", "A"),          // 21 with three cards
                    cards("10", "5", "6"),
                    cards("K", "Q", "5"),          // bust
                    cards("2", "3")
            );
        }

        @ParameterizedTest(name = "{0} is not blackjack")
        @MethodSource("notBlackjackHands")
        void notBlackjack(List<String> input) {
            assertFalse(hand.isBlackjack(input));
        }

        @Test
        void elevenAcesTotal21ButNotBlackjack() {
            List<String> aces = new ArrayList<>(Collections.nCopies(11, "A"));
            assertEquals(21, hand.handValue(aces));
            assertFalse(hand.isBlackjack(aces));
        }

        @Test
        void blackjackValueIsConsistentWithHandValue() {
            List<String> bj = cards("A", "K");
            assertTrue(hand.isBlackjack(bj));
            assertEquals(21, hand.handValue(bj));
        }
    }

    // ------------------------------------------------------------------
    // R5: invalid input
    // ------------------------------------------------------------------
    @Nested
    @DisplayName("R5 - invalid input")
    class InvalidInput {

        @Test
        void handValueNullListThrows() {
            assertThrows(IllegalArgumentException.class, () -> hand.handValue(null));
        }

        @Test
        void isBlackjackNullListThrows() {
            assertThrows(IllegalArgumentException.class, () -> hand.isBlackjack(null));
        }

        @Test
        void handValueListWithOnlyNullThrows() {
            assertThrows(IllegalArgumentException.class,
                    () -> hand.handValue(cards((String) null)));
        }

        @Test
        void handValueListContainingNullThrows() {
            assertThrows(IllegalArgumentException.class,
                    () -> hand.handValue(cards("A", null, "K")));
        }

        @Test
        void handValueNullAtEndThrows() {
            assertThrows(IllegalArgumentException.class,
                    () -> hand.handValue(cards("2", "3", null)));
        }

        @Test
        void isBlackjackListContainingNullThrows() {
            assertThrows(IllegalArgumentException.class,
                    () -> hand.isBlackjack(cards("A", null)));
        }

        @Test
        void isBlackjackNullInNonTwoCardHandThrows() {
            assertThrows(IllegalArgumentException.class,
                    () -> hand.isBlackjack(cards((String) null)));
            assertThrows(IllegalArgumentException.class,
                    () -> hand.isBlackjack(cards("A", "K", null)));
        }

        @ParameterizedTest(name = "handValue rejects \"{0}\"")
        @ValueSource(strings = {"1", "11", "Z", "", "0", "-1", "12", "01", "a", "k", "j", "q",
                "Ace", "King", "T", " A", "A ", "10 ", "1O", "*"})
        void handValueUnknownRankThrows(String badRank) {
            assertThrows(IllegalArgumentException.class, () -> hand.handValue(cards(badRank)));
        }

        @ParameterizedTest(name = "isBlackjack rejects \"{0}\"")
        @ValueSource(strings = {"1", "11", "Z", "", "0", "a", "T"})
        void isBlackjackUnknownRankThrows(String badRank) {
            assertThrows(IllegalArgumentException.class, () -> hand.isBlackjack(cards("A", badRank)));
        }

        @Test
        void handValueUnknownRankAfterValidCardsThrows() {
            assertThrows(IllegalArgumentException.class,
                    () -> hand.handValue(cards("A", "K", "Z")));
        }

        @Test
        void handValueUnknownRankEvenWhenBustThrows() {
            assertThrows(IllegalArgumentException.class,
                    () -> hand.handValue(cards("K", "Q", "J", "1")));
        }

        @Test
        void isBlackjackUnknownRankInSingleCardHandThrows() {
            assertThrows(IllegalArgumentException.class,
                    () -> hand.isBlackjack(cards("Z")));
        }

        @Test
        void isBlackjackUnknownRankInThreeCardHandThrows() {
            assertThrows(IllegalArgumentException.class,
                    () -> hand.isBlackjack(cards("A", "K", "11")));
        }

        @Test
        void isBlackjackUnknownRankFirstThrows() {
            assertThrows(IllegalArgumentException.class,
                    () -> hand.isBlackjack(cards("1", "K")));
        }
    }

    // ------------------------------------------------------------------
    // General behaviour
    // ------------------------------------------------------------------
    @Nested
    @DisplayName("General behaviour")
    class General {

        @Test
        void acceptsImmutableLists() {
            assertEquals(21, hand.handValue(List.of("A", "K")));
            assertTrue(hand.isBlackjack(List.of("A", "K")));
        }

        @Test
        void doesNotModifyInputList() {
            List<String> input = new ArrayList<>(Arrays.asList("A", "A", "K"));
            List<String> copy = new ArrayList<>(input);
            hand.handValue(input);
            hand.isBlackjack(input);
            assertEquals(copy, input);
        }

        @Test
        void instanceIsReusableAcrossCalls() {
            assertEquals(12, hand.handValue(cards("A", "A")));
            assertEquals(21, hand.handValue(cards("A", "K")));
            assertEquals(0, hand.handValue(new ArrayList<>()));
            assertEquals(12, hand.handValue(cards("A", "A")));
        }

        @Test
        void exceptionDoesNotBreakLaterCalls() {
            assertThrows(IllegalArgumentException.class, () -> hand.handValue(cards("Z")));
            assertDoesNotThrow(() -> hand.handValue(cards("A")));
            assertEquals(11, hand.handValue(cards("A")));
        }

        @Test
        void allValidRanksAccepted() {
            for (String rank : new String[]{"A", "2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K"}) {
                assertDoesNotThrow(() -> hand.handValue(cards(rank)), "rank " + rank);
                assertDoesNotThrow(() -> hand.isBlackjack(cards(rank)), "rank " + rank);
            }
        }

        @Test
        void fullDeckOfRanksValue() {
            // A..K once each: 2..10 = 54, J+Q+K = 30, A = 11 -> 95, reduced ace -> 85
            List<String> all = cards("A", "2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K");
            assertEquals(85, hand.handValue(all));
        }
    }
}
```

Notes on what the tests assume, all taken from the spec:
- Ranks must match exactly and are case-sensitive, so `"a"`, `" A"` and `"01"` count as unknown ranks and must throw `IllegalArgumentException`.
- `isBlackjack` has to check every card, even when the hand is not two cards long. For example, `[A, K, "11"]` must throw rather than just return `false`.
- An ace is reduced only while the total is over 21. A hand that totals exactly 21 keeps its ace at 11.
