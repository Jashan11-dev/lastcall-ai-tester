# S15 · Par Level Ordering

**Context.** Each week the bar restocks liquor up to a "par level". The supplier only sells full cases.

**Class under test.** `ParLevelOrderingImpl` — public class with a public no-argument constructor, implementing the `ParLevelOrdering` interface below. All classes are in the default package (no package declaration).

**Method.** `int bottlesToOrder(int onHand, int parLevel, int caseSize)`

**Requirements**
- **R1** If `onHand` is greater than or equal to `parLevel`, return 0.
- **R2** Otherwise, the shortfall (`parLevel - onHand`) is rounded **up** to a whole number of cases, and the method returns the number of bottles in those cases. Example: (5, 12, 6) → shortfall 7 → 2 cases → 12.
- **R3** The result is always a multiple of `caseSize`.
- **R4** Throw `IllegalArgumentException` if `onHand` or `parLevel` is negative, or if `caseSize` is less than 1.
