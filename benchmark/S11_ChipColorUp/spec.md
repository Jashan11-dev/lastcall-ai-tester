# S11 · Chip Colour-Up

**Context.** When a player leaves a table, the dealer "colours up" their chips into the fewest chips possible. Chip values are $100, $25, $5 and $1. Amounts here are whole dollars.

**Class under test.** `ChipColorUpImpl` — public class with a public no-argument constructor, implementing the `ChipColorUp` interface below. All classes are in the default package (no package declaration).

**Method.** `Map<Integer, Integer> colorUp(int amountDollars)` — keys are chip values in dollars, values are chip counts.

**Requirements**
- **R1** Uses the fewest chips: take as many $100 chips as possible, then $25, then $5, then $1. Example: 137 → {100: 1, 25: 1, 5: 2, 1: 2}.
- **R2** The returned map always contains exactly the four keys 100, 25, 5 and 1, including keys whose count is 0.
- **R3** Iterating over the map gives the keys in descending order: 100, 25, 5, 1.
- **R4** An amount of 0 returns all four keys with count 0.
- **R5** If `amountDollars` is negative, throw `IllegalArgumentException`.
