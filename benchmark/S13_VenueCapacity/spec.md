# S13 · Venue Capacity Counter

**Context.** Door staff track how many guests are inside so the bar never goes over its licensed capacity.

**Class under test.** `VenueCapacityImpl` — public class implementing the `VenueCapacity` interface below, with a public constructor `VenueCapacityImpl(int maxCapacity)`. A new counter starts with 0 guests inside. All classes are in the default package (no package declaration).

**Methods.** `boolean admit()`, `void leave()`, `int currentCount()`, `int remaining()`

**Requirements**
- **R1** The constructor throws `IllegalArgumentException` if `maxCapacity` is less than 1.
- **R2** `admit()`: if the count is below the maximum, add one guest and return `true`; if the venue is full, return `false` and leave the count unchanged.
- **R3** `leave()`: remove one guest. If nobody is inside, throw `IllegalStateException` and leave the count at 0.
- **R4** `currentCount()` returns the number of guests inside; `remaining()` returns `maxCapacity - currentCount()`.
- **R5** After a guest leaves a full venue, a new guest can be admitted again.
