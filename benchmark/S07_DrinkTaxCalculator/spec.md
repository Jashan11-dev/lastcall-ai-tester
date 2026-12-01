# S07 · Drink Tax Calculator

**Context.** In a BC restaurant, GST applies to everything and PST applies to alcohol. All amounts are integer cents.

**Class under test.** `DrinkTaxCalculatorImpl` — public class with a public no-argument constructor, implementing the `DrinkTaxCalculator` interface below. All classes are in the default package (no package declaration).

**Method.** `int totalCents(int subtotalCents, boolean alcoholic)`

**Requirements**
- **R1** GST is 5% of the subtotal and applies to every item.
- **R2** PST is 10% of the subtotal and applies **only** when `alcoholic` is true.
- **R3** Each tax is calculated and rounded **separately** to the nearest cent, with exact halves rounding up. Example: alcoholic 875 → GST 43.75 → 44, PST 87.5 → 88, total 1007.
- **R4** Returns subtotal + GST + PST. A subtotal of 0 returns 0.
- **R5** If `subtotalCents` is negative, throw `IllegalArgumentException`.
