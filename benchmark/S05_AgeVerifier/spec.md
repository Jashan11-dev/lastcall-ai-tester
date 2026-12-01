# S05 · Age Verifier

**Context.** Under BC's Serving It Right rules, a guest must be at least 19 to be served alcohol.

**Class under test.** `AgeVerifierImpl` — public class with a public no-argument constructor, implementing the `AgeVerifier` interface below. All classes are in the default package (no package declaration). Uses `java.time.LocalDate`.

**Method.** `boolean isOfAge(LocalDate birthDate, LocalDate today)`

**Requirements**
- **R1** Returns `true` if `today` is on or after the guest's 19th birthday, otherwise `false`. The 19th birthday itself counts as of age.
- **R2** A guest born on February 29 has their 19th birthday on February 29 if that year is a leap year, otherwise on **March 1**.
- **R3** If either argument is `null`, throw `IllegalArgumentException`.
- **R4** If `birthDate` is after `today`, throw `IllegalArgumentException`.
