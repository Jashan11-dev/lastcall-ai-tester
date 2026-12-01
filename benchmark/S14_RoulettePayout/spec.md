# S14 · Roulette Payout

**Context.** A single-zero (European) roulette wheel has numbers 0–36. The result is the player's **net** gain (positive) or loss (negative) in integer cents.

**Class under test.** `RoulettePayoutImpl` — public class with a public no-argument constructor, implementing the `RoulettePayout` interface below. The `BetType` enum is also provided. All classes are in the default package (no package declaration).

**Method.** `int netResultCents(BetType type, int pickedNumber, int winningNumber, int betCents)`

**Requirements**
- **R1** `STRAIGHT`: wins if `winningNumber == pickedNumber` and pays 35:1 (net = +35 × bet); otherwise net = −bet. For `STRAIGHT`, `pickedNumber` must be 0–36, otherwise throw `IllegalArgumentException`. For the other bet types `pickedNumber` is ignored.
- **R2** The red numbers are exactly: 1, 3, 5, 7, 9, 12, 14, 16, 18, 19, 21, 23, 25, 27, 30, 32, 34, 36. Every other non-zero number is black.
- **R3** `RED`, `BLACK`, `EVEN` and `ODD` pay 1:1 (net = +bet) on a win and net = −bet on a loss.
- **R4** 0 is neither red, black, even nor odd: `RED`, `BLACK`, `EVEN` and `ODD` all lose when 0 comes up.
- **R5** Throw `IllegalArgumentException` if `type` is null, if `winningNumber` is outside 0–36, or if `betCents` is 0 or negative.
