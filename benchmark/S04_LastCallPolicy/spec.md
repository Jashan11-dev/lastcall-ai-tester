# S04 · Last Call Policy

**Context.** The bar's liquor service status depends on the time of night. Time is a 24-hour clock and the service window crosses midnight.

**Class under test.** `LastCallPolicyImpl` — public class with a public no-argument constructor, implementing the `LastCallPolicy` interface below. The `ServiceStatus` enum is also provided. All classes are in the default package (no package declaration).

**Method.** `ServiceStatus statusAt(int hour, int minute)`

**Requirements**
- **R1** `OPEN` from 11:00 (inclusive) through 00:29, crossing midnight (so 23:59 and 00:00 are `OPEN`).
- **R2** `LAST_CALL` from 00:30 through 00:59.
- **R3** `CLOSED` from 01:00 through 10:59.
- **R4** `hour` must be 0–23 and `minute` 0–59; otherwise throw `IllegalArgumentException`.
