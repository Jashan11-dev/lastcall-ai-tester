# S02 · Tip Calculator

**Context.** The POS suggests a tip on a guest's bill. All amounts are integer cents.

**Class under test.** `TipCalculatorImpl` — public class with a public no-argument constructor, implementing the `TipCalculator` interface below. All classes are in the default package (no package declaration).

**Method.** `int tipCents(int billCents, int percent)`

**Requirements**
- **R1** Returns `billCents * percent / 100`, rounded to the nearest cent; exact halves round **up** (e.g. 37.5 cents becomes 38).
- **R2** `percent` must be between 0 and 100 inclusive; 0 and 100 are both valid.
- **R3** If `percent` is below 0 or above 100, throw `IllegalArgumentException`.
- **R4** A bill of 0 is allowed (tip is 0). If `billCents` is negative, throw `IllegalArgumentException`.
- **R5** Bills up to 10,000,000 cents must be handled without overflow.
