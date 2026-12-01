# S01 · Tab Splitter

**Context.** A group at the bar wants to split one tab evenly. All amounts are integer cents.

**Class under test.** `TabSplitterImpl` — public class with a public no-argument constructor, implementing the `TabSplitter` interface below. All classes are in the default package (no package declaration).

**Method.** `int[] split(int totalCents, int people)`

**Requirements**
- **R1** Returns an array whose length equals `people`; element `i` is person `i`'s share.
- **R2** The shares always add up exactly to `totalCents`.
- **R3** Each person gets `totalCents / people` (integer division). The leftover cents (`totalCents % people`) are given one cent each to the first persons in the array (index 0, then 1, ...). Example: `split(1000, 3)` returns `[334, 333, 333]`.
- **R4** A `totalCents` of 0 is allowed and returns an array of zeros.
- **R5** If `people` is less than 1, throw `IllegalArgumentException`.
- **R6** If `totalCents` is negative, throw `IllegalArgumentException`.
