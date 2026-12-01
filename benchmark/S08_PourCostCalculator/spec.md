# S08 · Pour Cost Calculator

**Context.** Bar managers price cocktails from what one pour of a bottle costs. Money is integer cents, volume is millilitres.

**Class under test.** `PourCostCalculatorImpl` — public class with a public no-argument constructor, implementing the `PourCostCalculator` interface below. All classes are in the default package (no package declaration).

**Method.** `int costPerPourCents(int bottleCostCents, int bottleMl, int pourMl)`

**Requirements**
- **R1** Returns `bottleCostCents * pourMl / bottleMl`, rounded to the nearest cent with exact halves rounding up. The calculation must not lose precision by dividing before multiplying. Example: (3499, 750, 45) → 209.94 → 210.
- **R2** A pour equal to the whole bottle is allowed and returns the bottle cost.
- **R3** All three arguments must be greater than 0; otherwise throw `IllegalArgumentException`.
- **R4** If `pourMl` is larger than `bottleMl`, throw `IllegalArgumentException`.
