# S10 · Blackjack Payout

**Context.** At a casino-night table, the dealer settles each hand. All amounts are integer cents. The result is the player's **net** gain (positive) or loss (negative).

**Class under test.** `BlackjackPayoutImpl` — public class with a public no-argument constructor, implementing the `BlackjackPayout` interface below. The `Outcome` enum is also provided. All classes are in the default package (no package declaration).

**Method.** `int netResultCents(int betCents, Outcome outcome)`

**Requirements**
- **R1** `BLACKJACK` pays 3:2: net = bet × 1.5, rounded **down** to the cent. Example: bet 25 → 37.
- **R2** `WIN` pays 1:1 (net = +bet). `PUSH` returns net 0. `LOSE` gives net = −bet.
- **R3** `SURRENDER` loses half the bet; when the bet is odd, the half is rounded **up** against the player. Example: bet 25 → −13.
- **R4** If `betCents` is 0 or negative, throw `IllegalArgumentException`.
- **R5** If `outcome` is null, throw `IllegalArgumentException`.
