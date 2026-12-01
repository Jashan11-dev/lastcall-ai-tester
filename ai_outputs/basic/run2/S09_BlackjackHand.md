Here is a JUnit 5 test suite for `BlackjackHandImpl`. It covers each requirement (R1 to R5), including ace-reduction edge cases, the two-card rule for blackjack, and invalid-input handling for both methods.

```java
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Nested;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.Arguments;
import org.junit.jupiter.params.provider.MethodSource;
import org.junit.jupiter.params.provider.ValueSource;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;
import java.util.List;
import java.util.stream.Stream;

import static org.junit.jupiter.api.Assertions.*;

class BlackjackHandTest {

    private BlackjackHand hand;

    @BeforeEach
    void setUp() {
        hand = new BlackjackHandImpl();
    }

    // ---------------------------------------------------------------
    // R1: card values
    // ---------------------------------------------------------------
    @Nested
    @DisplayName("R1 - card values")
    class CardValues {

        static Stream<Arguments> singleCards() {
            return Stream.of(
                    Arguments.of("2", 2),
                    Arguments.of("3", 3),
                    Arguments.of("4", 4),
                    Arguments.of("5", 5),
                    Arguments.of("6", 6),
                    Arguments.of("7", 7),
                    Arguments.of("8", 8),
                    Arguments.of("9", 9),
                    Arguments.of("10", 10),
                    Arguments.of("J", 10),
                    Arguments.of("Q", 10),
                    Arguments.of("K", 10),
                    Arguments.of("A", 11)
            );
        }

        @ParameterizedTest(name = "[{0}] = {1}")
        @MethodSource("singleCards")
        void singleCardValue(String rank, int expected) {
            assertEquals(expected, hand.handValue(List.of(rank)));
        }

        @Test
        void numberCardsAreSummed() {
            assertEquals(2 + 3 + 4 + 5 + 6 + 7 + 8 + 9 + 10,
                    hand.handValue(List.of("2", "3", "4", "5", "6", "7", "8", "9", "10")));
        }

        @Test
        void faceCardsCountTen() {
            assertEquals(20, hand.handValue(List.of("J", "Q")));
            assertEquals(20, hand.handValue(List.of("K", "10")));
        }

        @Test
        void bustWithoutAcesIsNotCapped() {
            assertEquals(30, hand.handValue(List.of("K", "Q", "J")));
            assertEquals(22, hand.handValue(List.of("10", "5", "7")));
        }

        @Test
        void exactly21WithoutAces() {
            assertEquals(21, hand.handValue(List.of("7", "7", "7")));
        }
    }

    // ---------------------------------------------------------------
    // R2: aces
    // ---------------------------------------------------------------
    @Nested
    @DisplayName("R2 - ace handling")
    class Aces {

        static Stream<Arguments> aceHands() {
            return Stream.of(
                    // examples from the specification
                    Arguments.of(List.of("A", "K"), 21),
                    Arguments.of(List.of("A", "A"), 12),
                    Arguments.of(List.of("A", "A", "K"), 12),
                    // soft totals stay at 11
                    Arguments.of(List.of("A", "6"), 17),
                    Arguments.of(List.of("6", "A"), 17),
                    Arguments.of(List.of("A", "5", "5"), 21),
                    Arguments.of(List.of("A", "10"), 21),
                    // ace reduced when total goes over 21
                    Arguments.of(List.of("A", "5", "6"), 12),
                    Arguments.of(List.of("K", "Q", "A"), 21),
                    Arguments.of(List.of("10", "10", "A"), 21),
                    Arguments.of(List.of("A", "9", "A"), 21),
                    Arguments.of(List.of("A", "A", "9"), 21),
                    Arguments.of(List.of("A", "A", "A"), 13),
                    Arguments.of(List.of("A", "A", "A", "A"), 14),
                    Arguments.of(List.of("5", "6", "A", "A"), 13),
                    Arguments.of(List.of("A", "A", "8", "A"), 21),
                    // all aces reduced and still bust
                    Arguments.of(List.of("A", "A", "K", "Q"), 22),
                    Arguments.of(List.of("K", "Q", "J", "A"), 31),
                    // many aces
                    Arguments.of(Collections.nCopies(11, "A"), 21),
                    Arguments.of(Collections.nCopies(12, "A"), 12)
            );
        }

        @ParameterizedTest(name = "{0} = {1}")
        @MethodSource("aceHands")
        void aceHandValue(List<String> cards, int expected) {
            assertEquals(expected, hand.handValue(cards));
        }

        @Test
        void aceOrderDoesNotMatter() {
            assertEquals(hand.handValue(List.of("A", "K", "5")),
                    hand.handValue(List.of("K", "5", "A")));
            assertEquals(16, hand.handValue(List.of("K", "5", "A")));
        }
    }

    // ---------------------------------------------------------------
    // R3: empty hand
    // ---------------------------------------------------------------
    @Nested
    @DisplayName("R3 - empty hand")
    class EmptyHand {

        @Test
        void emptyListHasValueZero() {
            assertEquals(0, hand.handValue(List.of()));
        }

        @Test
        void emptyMutableListHasValueZero() {
            assertEquals(0, hand.handValue(new ArrayList<>()));
        }

        @Test
        void emptyListIsNotBlackjack() {
            assertFalse(hand.isBlackjack(List.of()));
        }
    }

    // ---------------------------------------------------------------
    // R4: isBlackjack
    // ---------------------------------------------------------------
    @Nested
    @DisplayName("R4 - isBlackjack")
    class Blackjack {

        static Stream<List<String>> blackjacks() {
            return Stream.of(
                    List.of("A", "K"),
                    List.of("K", "A"),
                    List.of("A", "Q"),
                    List.of("A", "J"),
                    List.of("A", "10"),
                    List.of("10", "A")
            );
        }

        static Stream<List<String>> notBlackjacks() {
            return Stream.of(
                    List.of("A"),                 // one card
                    List.of("K"),
                    List.of("A", "A"),            // two cards, 12
                    List.of("K", "Q"),            // two cards, 20
                    List.of("A", "9"),            // two cards, 20
                    List.of("10", "J"),
                    List.of("A", "5", "5"),       // 21 with three cards
                    List.of("7", "7", "7"),       // 21 with three cards
                    List.of("K", "Q", "A"),       // 21 with three cards
                    List.of("A", "A", "9"),       // 21 with three cards
                    List.of("K", "Q", "J")        // bust
            );
        }

        @ParameterizedTest(name = "{0} is blackjack")
        @MethodSource("blackjacks")
        void twoCardTwentyOneIsBlackjack(List<String> cards) {
            assertTrue(hand.isBlackjack(cards));
        }

        @ParameterizedTest(name = "{0} is not blackjack")
        @MethodSource("notBlackjacks")
        void otherHandsAreNotBlackjack(List<String> cards) {
            assertFalse(hand.isBlackjack(cards));
        }

        @Test
        void twentyOneButThreeCardsIsNotBlackjack() {
            List<String> cards = List.of("A", "5", "5");
            assertEquals(21, hand.handValue(cards));
            assertFalse(hand.isBlackjack(cards));
        }
    }

    // ---------------------------------------------------------------
    // R5: invalid input
    // ---------------------------------------------------------------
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
        void handValueListContainingNullThrows() {
            assertThrows(IllegalArgumentException.class,
                    () -> hand.handValue(Arrays.asList("A", null)));
            assertThrows(IllegalArgumentException.class,
                    () -> hand.handValue(Collections.singletonList(null)));
            assertThrows(IllegalArgumentException.class,
                    () -> hand.handValue(Arrays.asList("5", "6", null)));
        }

        @Test
        void isBlackjackListContainingNullThrows() {
            assertThrows(IllegalArgumentException.class,
                    () -> hand.isBlackjack(Arrays.asList("A", null)));
            assertThrows(IllegalArgumentException.class,
                    () -> hand.isBlackjack(Collections.singletonList(null)));
            assertThrows(IllegalArgumentException.class,
                    () -> hand.isBlackjack(Arrays.asList("A", "K", null)));
        }

        @ParameterizedTest(name = "handValue rejects \"{0}\"")
        @ValueSource(strings = {"1", "11", "Z", "0", "", " ", "B", "a", "k", "j", "q", "AA", "10 ", " A", "-1", "01", "T", "Joker"})
        void handValueUnknownRankThrows(String rank) {
            assertThrows(IllegalArgumentException.class,
                    () -> hand.handValue(List.of(rank)));
        }

        @ParameterizedTest(name = "handValue rejects \"{0}\" among valid cards")
        @ValueSource(strings = {"1", "11", "Z"})
        void handValueUnknownRankAmongValidCardsThrows(String rank) {
            assertThrows(IllegalArgumentException.class,
                    () -> hand.handValue(List.of("A", "K", rank)));
            assertThrows(IllegalArgumentException.class,
                    () -> hand.handValue(List.of(rank, "5")));
        }

        @ParameterizedTest(name = "isBlackjack rejects \"{0}\"")
        @ValueSource(strings = {"1", "11", "Z", "0", "", "a", "AA"})
        void isBlackjackUnknownRankThrows(String rank) {
            // two-card hand
            assertThrows(IllegalArgumentException.class,
                    () -> hand.isBlackjack(List.of("A", rank)));
            // one-card hand: must throw, not just return false for the wrong size
            assertThrows(IllegalArgumentException.class,
                    () -> hand.isBlackjack(List.of(rank)));
            // three-card hand
            assertThrows(IllegalArgumentException.class,
                    () -> hand.isBlackjack(List.of("A", "K", rank)));
        }

        @Test
        void isBlackjackInvalidRankInThreeCardHandThrows() {
            assertThrows(IllegalArgumentException.class,
                    () -> hand.isBlackjack(List.of("5", "6", "Z")));
        }
    }

    // ---------------------------------------------------------------
    // General behaviour
    // ---------------------------------------------------------------
    @Nested
    @DisplayName("General behaviour")
    class General {

        @Test
        void acceptsUnmodifiableList() {
            assertDoesNotThrow(() -> hand.handValue(List.of("A", "K")));
            assertDoesNotThrow(() -> hand.isBlackjack(List.of("A", "K")));
        }

        @Test
        void doesNotModifyInputList() {
            List<String> cards = new ArrayList<>(List.of("A", "A", "K"));
            List<String> copy = new ArrayList<>(cards);
            hand.handValue(cards);
            hand.isBlackjack(cards);
            assertEquals(copy, cards);
        }

        @Test
        void repeatedCallsGiveSameResult() {
            List<String> cards = List.of("A", "A", "K");
            assertEquals(12, hand.handValue(cards));
            assertEquals(12, hand.handValue(cards));
            assertTrue(hand.isBlackjack(List.of("A", "K")));
            assertTrue(hand.isBlackjack(List.of("A", "K")));
        }

        @Test
        void separateInstancesAgree() {
            BlackjackHand other = new BlackjackHandImpl();
            assertEquals(hand.handValue(List.of("A", "5", "6")),
                    other.handValue(List.of("A", "5", "6")));
        }
    }
}
```

Notes:
- The invalid-rank tests treat any string that is not exactly one of `"A"`, `"2"` to `"10"`, `"J"`, `"Q"`, `"K"` as unknown. That includes lowercase ranks such as `"a"`, values with extra spaces such as `" A"`, and `"01"`. This follows R1, which lists the valid strings exactly.
- `isBlackjack` is expected to check the input even when the hand is the wrong size. A one-card hand with a bad rank must throw instead of returning `false` (R5 applies to both methods).
