# S12 · Shift Pay Calculator

**Context.** Under BC daily overtime rules, a server's pay for one shift depends on how long they worked. Money is integer cents; time is whole minutes.

**Class under test.** `ShiftPayCalculatorImpl` — public class with a public no-argument constructor, implementing the `ShiftPayCalculator` interface below. All classes are in the default package (no package declaration).

**Method.** `int grossPayCents(int hourlyRateCents, int minutesWorked)`

**Requirements**
- **R1** The first 480 minutes (8 hours) are paid at the regular hourly rate.
- **R2** Minutes after 480 up to and including minute 720 (hours 8–12) are paid at 1.5× the rate.
- **R3** Minutes after 720 (over 12 hours) are paid at 2× the rate.
- **R4** Pay is calculated exactly (rate × minutes / 60 for each band) and rounded **once** at the end to the nearest cent, with exact halves rounding up. Example: rate 2000, 540 minutes → 16000 + 3000 = 19000.
- **R5** Throw `IllegalArgumentException` if `hourlyRateCents` is 0 or negative, if `minutesWorked` is negative, or if `minutesWorked` is greater than 1440. 0 minutes is allowed and pays 0.
