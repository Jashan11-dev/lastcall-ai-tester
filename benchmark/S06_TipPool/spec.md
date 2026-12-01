# S06 · Tip Pool

**Context.** At the end of the night the pooled tips are shared among staff in proportion to minutes worked. All amounts are integer cents.

**Class under test.** `TipPoolImpl` — public class with a public no-argument constructor, implementing the `TipPool` interface below. All classes are in the default package (no package declaration).

**Method.** `Map<String, Integer> distribute(int poolCents, Map<String, Integer> minutesWorked)` — keys are employee names, values are minutes worked; the result maps each name to their share in cents.

**Requirements**
- **R1** Each employee first receives `floor(poolCents * minutes / totalMinutes)`.
- **R2** Leftover cents (`poolCents` minus the sum of the floored shares) are handed out one cent each, starting with the employee whose exact share had the largest fractional part. Ties are broken alphabetically by name (A before Z). Example: pool 100, {A: 10, B: 20} → {A: 33, B: 67}.
- **R3** The shares always add up exactly to `poolCents`.
- **R4** The result contains every employee from the input, including employees with 0 minutes (who receive 0).
- **R5** Throw `IllegalArgumentException` if `poolCents` is negative, if `minutesWorked` is null or empty, if any minutes value is negative, or if total minutes is 0.
