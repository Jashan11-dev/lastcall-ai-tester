Here is a JUnit 5 test suite for `AgeVerifierImpl` covering every requirement (R1 to R4), including the boundary dates around the 19th birthday and the February 29 rule.

A note on R2: a person born on February 29 was born in a leap year. Their 19th birthday falls 19 years later, which is an odd number, so that year can never be a leap year (leap years are always multiples of 4). That means the "Feb 29 in a leap year" branch of R2 can never actually happen. In practice the 19th birthday is **always March 1**. The tests focus on that, and especially on the common bug where `birthDate.plusYears(19)` clamps the date to **February 28**, which would wrongly report the guest as of age one day early.

```java
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Nested;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;

import java.time.LocalDate;

import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;
import static org.junit.jupiter.api.Assertions.assertEquals;

class AgeVerifierTest {

    private AgeVerifier verifier;

    @BeforeEach
    void setUp() {
        verifier = new AgeVerifierImpl();
    }

    // ------------------------------------------------------------------
    // R1: of age on or after the 19th birthday
    // ------------------------------------------------------------------
    @Nested
    @DisplayName("R1 - 19th birthday boundary")
    class NineteenthBirthday {

        @Test
        @DisplayName("Exactly the 19th birthday counts as of age")
        void exactNineteenthBirthdayIsOfAge() {
            assertTrue(verifier.isOfAge(LocalDate.of(2007, 6, 15), LocalDate.of(2026, 6, 15)));
        }

        @Test
        @DisplayName("Day before the 19th birthday is not of age")
        void dayBeforeNineteenthBirthdayIsNotOfAge() {
            assertFalse(verifier.isOfAge(LocalDate.of(2007, 6, 15), LocalDate.of(2026, 6, 14)));
        }

        @Test
        @DisplayName("Day after the 19th birthday is of age")
        void dayAfterNineteenthBirthdayIsOfAge() {
            assertTrue(verifier.isOfAge(LocalDate.of(2007, 6, 15), LocalDate.of(2026, 6, 16)));
        }

        @Test
        @DisplayName("Turning 19 this calendar year but birthday not reached yet is not of age")
        void sameYearBeforeBirthdayIsNotOfAge() {
            assertFalse(verifier.isOfAge(LocalDate.of(2007, 12, 31), LocalDate.of(2026, 1, 1)));
        }

        @Test
        @DisplayName("One month before the 19th birthday is not of age")
        void monthBeforeIsNotOfAge() {
            assertFalse(verifier.isOfAge(LocalDate.of(2007, 6, 15), LocalDate.of(2026, 5, 15)));
        }

        @Test
        @DisplayName("Year rollover: birthday Dec 31, today Dec 31 nineteen years later")
        void yearEndBirthday() {
            assertTrue(verifier.isOfAge(LocalDate.of(2006, 12, 31), LocalDate.of(2025, 12, 31)));
            assertFalse(verifier.isOfAge(LocalDate.of(2006, 12, 31), LocalDate.of(2025, 12, 30)));
        }

        @Test
        @DisplayName("Year rollover: birthday Jan 1")
        void yearStartBirthday() {
            assertTrue(verifier.isOfAge(LocalDate.of(2007, 1, 1), LocalDate.of(2026, 1, 1)));
            assertFalse(verifier.isOfAge(LocalDate.of(2007, 1, 1), LocalDate.of(2025, 12, 31)));
        }

        @Test
        @DisplayName("18 years old is not of age")
        void eighteenIsNotOfAge() {
            assertFalse(verifier.isOfAge(LocalDate.of(2008, 3, 10), LocalDate.of(2026, 3, 10)));
        }

        @Test
        @DisplayName("Well over 19 is of age")
        void wellOverNineteenIsOfAge() {
            assertTrue(verifier.isOfAge(LocalDate.of(1950, 4, 20), LocalDate.of(2026, 12, 1)));
        }

        @Test
        @DisplayName("Born today (age zero) is not of age and does not throw")
        void bornTodayIsNotOfAge() {
            LocalDate d = LocalDate.of(2026, 12, 1);
            assertFalse(verifier.isOfAge(d, d));
        }

        @Test
        @DisplayName("Age is not computed from approximate day counts (365 * 19)")
        void notBasedOnFixedDayCount() {
            LocalDate birth = LocalDate.of(2007, 6, 15);
            // 365 * 19 days later is before the real birthday because of leap days
            LocalDate approx = birth.plusDays(365L * 19);
            assertTrue(approx.isBefore(LocalDate.of(2026, 6, 15)));
            assertFalse(verifier.isOfAge(birth, approx));
        }

        @ParameterizedTest(name = "born {0}, today {1} -> {2}")
        @CsvSource({
                "2007-06-15, 2026-06-15, true",
                "2007-06-15, 2026-06-14, false",
                "2000-01-01, 2019-01-01, true",
                "2000-01-01, 2018-12-31, false",
                "2007-03-01, 2026-03-01, true",
                "2007-03-01, 2026-02-28, false",
                "2005-02-28, 2024-02-28, true",
                "2005-02-28, 2024-02-27, false",
                "2005-02-28, 2024-02-29, true",
                "1990-07-04, 2026-12-01, true",
                "2010-05-05, 2026-12-01, false"
        })
        void boundaryTable(String birth, String today, boolean expected) {
            assertEquals(expected, verifier.isOfAge(LocalDate.parse(birth), LocalDate.parse(today)));
        }
    }

    // ------------------------------------------------------------------
    // R2: born on February 29
    // ------------------------------------------------------------------
    @Nested
    @DisplayName("R2 - February 29 birthdays")
    class LeapDayBirthdays {

        @Test
        @DisplayName("Born Feb 29 2000: of age on March 1 2019")
        void leapBabyOfAgeOnMarchFirst() {
            assertTrue(verifier.isOfAge(LocalDate.of(2000, 2, 29), LocalDate.of(2019, 3, 1)));
        }

        @Test
        @DisplayName("Born Feb 29 2000: NOT of age on Feb 28 2019")
        void leapBabyNotOfAgeOnFebTwentyEighth() {
            assertFalse(verifier.isOfAge(LocalDate.of(2000, 2, 29), LocalDate.of(2019, 2, 28)));
        }

        @Test
        @DisplayName("Born Feb 29 2004: NOT of age on Feb 28 2023, of age on March 1 2023")
        void leapBaby2004() {
            assertFalse(verifier.isOfAge(LocalDate.of(2004, 2, 29), LocalDate.of(2023, 2, 28)));
            assertTrue(verifier.isOfAge(LocalDate.of(2004, 2, 29), LocalDate.of(2023, 3, 1)));
        }

        @Test
        @DisplayName("Born Feb 29 2008: NOT of age on Feb 28 2027, of age on March 1 2027")
        void leapBaby2008() {
            assertFalse(verifier.isOfAge(LocalDate.of(2008, 2, 29), LocalDate.of(2027, 2, 28)));
            assertTrue(verifier.isOfAge(LocalDate.of(2008, 2, 29), LocalDate.of(2027, 3, 1)));
        }

        @Test
        @DisplayName("Born Feb 29 2008: not of age well before, of age well after")
        void leapBabyFarFromBoundary() {
            assertFalse(verifier.isOfAge(LocalDate.of(2008, 2, 29), LocalDate.of(2027, 1, 15)));
            assertTrue(verifier.isOfAge(LocalDate.of(2008, 2, 29), LocalDate.of(2027, 3, 2)));
            assertTrue(verifier.isOfAge(LocalDate.of(2008, 2, 29), LocalDate.of(2028, 2, 29)));
        }

        @Test
        @DisplayName("Born Feb 29 1996: of age decades later on a Feb 29")
        void leapBabyLongAfter() {
            assertTrue(verifier.isOfAge(LocalDate.of(1996, 2, 29), LocalDate.of(2024, 2, 29)));
        }

        @Test
        @DisplayName("Born Feb 29: still 18 on a Feb 29 one leap cycle short (age 16)")
        void leapBabyYoungOnLeapDay() {
            assertFalse(verifier.isOfAge(LocalDate.of(2008, 2, 29), LocalDate.of(2024, 2, 29)));
        }

        @Test
        @DisplayName("Born Feb 28 in a leap year is unaffected by R2")
        void bornFebTwentyEighthLeapYear() {
            assertTrue(verifier.isOfAge(LocalDate.of(2008, 2, 28), LocalDate.of(2027, 2, 28)));
            assertFalse(verifier.isOfAge(LocalDate.of(2008, 2, 28), LocalDate.of(2027, 2, 27)));
        }

        @Test
        @DisplayName("Born March 1 in a leap year is unaffected by R2")
        void bornMarchFirstLeapYear() {
            assertTrue(verifier.isOfAge(LocalDate.of(2008, 3, 1), LocalDate.of(2027, 3, 1)));
            assertFalse(verifier.isOfAge(LocalDate.of(2008, 3, 1), LocalDate.of(2027, 2, 28)));
        }
    }

    // ------------------------------------------------------------------
    // R3: null arguments
    // ------------------------------------------------------------------
    @Nested
    @DisplayName("R3 - null arguments")
    class NullArguments {

        @Test
        void nullBirthDateThrows() {
            assertThrows(IllegalArgumentException.class,
                    () -> verifier.isOfAge(null, LocalDate.of(2026, 12, 1)));
        }

        @Test
        void nullTodayThrows() {
            assertThrows(IllegalArgumentException.class,
                    () -> verifier.isOfAge(LocalDate.of(2000, 1, 1), null));
        }

        @Test
        void bothNullThrows() {
            assertThrows(IllegalArgumentException.class,
                    () -> verifier.isOfAge(null, null));
        }
    }

    // ------------------------------------------------------------------
    // R4: birthDate after today
    // ------------------------------------------------------------------
    @Nested
    @DisplayName("R4 - birth date in the future")
    class FutureBirthDate {

        @Test
        void birthDateOneDayAfterTodayThrows() {
            assertThrows(IllegalArgumentException.class,
                    () -> verifier.isOfAge(LocalDate.of(2026, 12, 2), LocalDate.of(2026, 12, 1)));
        }

        @Test
        void birthDateFarInFutureThrows() {
            assertThrows(IllegalArgumentException.class,
                    () -> verifier.isOfAge(LocalDate.of(2100, 1, 1), LocalDate.of(2026, 12, 1)));
        }

        @Test
        void birthDateYearsAfterTodayThrows() {
            // today is before birthDate even though both are "old" dates
            assertThrows(IllegalArgumentException.class,
                    () -> verifier.isOfAge(LocalDate.of(2000, 1, 1), LocalDate.of(1980, 1, 1)));
        }

        @Test
        void birthDateEqualToTodayDoesNotThrow() {
            LocalDate d = LocalDate.of(2026, 12, 1);
            assertFalse(verifier.isOfAge(d, d));
        }
    }
}
```

What the tests cover:

- **R1:** the exact 19th birthday (true), the day before (false), the day after (true), year-start and year-end birthdays, a guest who turns 19 this calendar year but hasn't had their birthday yet, and a check that age isn't worked out from a rough `365 * 19` day count.
- **R2:** Feb 29 birthdays checked on Feb 28 (false) and March 1 (true) in the 19th-birthday year. This catches implementations that rely on `plusYears(19)`, which clamps to Feb 28. It also checks that Feb 28 and March 1 birthdays in leap years are unaffected.
- **R3:** a null `birthDate`, a null `today`, and both null.
- **R4:** `birthDate` one day after `today` and far after `today` both throw. `birthDate == today` is allowed and returns false.
