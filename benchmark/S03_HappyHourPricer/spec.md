# S03 · Happy Hour Pricer

**Context.** Drinks are discounted during happy hour. All amounts are integer cents; time is a 24-hour clock.

**Class under test.** `HappyHourPricerImpl` — public class with a public no-argument constructor, implementing the `HappyHourPricer` interface below. All classes are in the default package (no package declaration).

**Method.** `int priceCents(int regularCents, int hour, int minute)`

**Requirements**
- **R1** Happy hour starts at 15:00 (inclusive) and ends at 18:00 (exclusive): 15:00 and 17:59 are happy hour, 14:59 and 18:00 are not.
- **R2** During happy hour the price is 25% off: discount = `regularCents * 25 / 100` using integer division (rounded down), price = `regularCents - discount`. Example: 999 → discount 249 → price 750.
- **R3** Outside happy hour, return `regularCents` unchanged.
- **R4** `hour` must be 0–23 and `minute` 0–59; otherwise throw `IllegalArgumentException`.
- **R5** If `regularCents` is negative, throw `IllegalArgumentException`. 0 is allowed.
