# S09 · Blackjack Hand

**Context.** A dealer-training app scores blackjack hands. Cards are given by rank only.

**Class under test.** `BlackjackHandImpl` — public class with a public no-argument constructor, implementing the `BlackjackHand` interface below. All classes are in the default package (no package declaration).

**Methods.** `int handValue(List<String> cards)` and `boolean isBlackjack(List<String> cards)`

**Requirements**
- **R1** Valid ranks are the strings `"A"`, `"2"` … `"10"`, `"J"`, `"Q"`, `"K"`. Number cards count their face value; `"J"`, `"Q"`, `"K"` count 10.
- **R2** An ace counts 11, but while the total is over 21, aces are changed from 11 to 1 one at a time (each ace can be reduced once). Examples: [A, K] = 21, [A, A] = 12, [A, A, K] = 12.
- **R3** An empty list has value 0.
- **R4** `isBlackjack` returns `true` only if the hand has exactly two cards with a value of 21.
- **R5** For both methods: if the list is null, contains null, or contains an unknown rank (e.g. `"1"`, `"11"`, `"Z"`), throw `IllegalArgumentException`.
