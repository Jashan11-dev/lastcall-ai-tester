Here is a JUnit 5 test suite for `AgeVerifierImpl`. It covers the 19th-birthday boundary (R1), the February 29 rule (R2), null arguments (R3) and a birth date after `today` (R4).

A note on R2: a leap year is always divisible by 4, and 19 is not, so a guest born on February 29 never has a leap-year 19th birthday. Their 19th birthday is therefore always March 1. The tests check this directly. They also guard against a common bug: `LocalDate.plusYears(19)` moves Feb 29 to **Feb 28**, which would mark the guest of age one day early.

```java
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Nested;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;

import java.time.LocalDate;

import static org.junit.jupiter.api.Assertions.*;

class AgeVerifierTest {

    private final AgeVerifier verifier = new AgeVerifierImpl();

    private static LocalDate d(int y, int m, int day) {
        return LocalDate.of(y, m, day);
    }

    // ---------------------------------------------------------------
    // R1: of age on or after the 19th birthday
    // ---------------------------------------------------------------
    @Nested
    @DisplayName("R1 - 19th birthday boundary")
    class BirthdayBoundary {

        @Test
        @DisplayName("Exactly the 19th birthday counts as of age")
        void exactlyNineteenthBirthdayIsOfAge() {
            assertTrue(verifier.isOfAge(d(2000, 6, 15), d(2019, 6, 15)));
        }

        @Test
        @DisplayName("Day before the 19th birthday is not of age")
        void dayBeforeNineteenthBirthdayIsNotOfAge() {
            assertFalse(verifier.isOfAge(d(2000, 6, 15), d(2019, 6, 14)));
        }

        @Test
        @DisplayName("Day after the 19th birthday is of age")
        void dayAfterNineteenthBirthdayIsOfAge() {
            assertTrue(verifier.isOfAge(d(2000, 6, 15), d(2019, 6, 16)));
        }

        @Test
        @DisplayName("18th birthday is not of age")
        void eighteenthBirthdayIsNotOfAge() {
            assertFalse(verifier.isOfAge(d(2000, 6, 15), d(2018, 6, 15)));
        }

        @Test
        @DisplayName("20th birthday is of age")
        void twentiethBirthdayIsOfAge() {
            assertTrue(verifier.isOfAge(d(2000, 6, 15), d(2020, 6, 15)));
        }

        @Test
        @DisplayName("Much older guest is of age")
        void muchOlderGuestIsOfAge() {
            assertTrue(verifier.isOfAge(d(1950, 1, 1), d(2026, 12, 1)));
        }

        @Test
        @DisplayName("Birth date equal to today (newborn) is not of age and does not throw")
        void birthDateEqualsTodayIsNotOfAge() {
            assertFalse(verifier.isOfAge(d(2026, 12, 1), d(2026, 12, 1)));
        }

        @Test
        @DisplayName("Same year as 19th birthday but earlier month is not of age")
        void earlierMonthInNineteenthYearIsNotOfAge() {
            assertFalse(verifier.isOfAge(d(2000, 12, 1), d(2019, 11, 30)));
        }

        @Test
        @DisplayName("Same year as 19th birthday but later month is of age")
        void laterMonthInNineteenthYearIsOfAge() {
            assertTrue(verifier.isOfAge(d(2000, 1, 31), d(2019, 2, 1)));
        }

        @Test
        @DisplayName("Year-end boundary: Dec 31 birthday")
        void yearEndBoundary() {
            assertFalse(verifier.isOfAge(d(2000, 12, 31), d(2019, 12, 30)));
            assertTrue(verifier.isOfAge(d(2000, 12, 31), d(2019, 12, 31)));
            assertTrue(verifier.isOfAge(d(2000, 12, 31), d(2020, 1, 1)));
        }

        @Test
        @DisplayName("Year-start boundary: Jan 1 birthday")
        void yearStartBoundary() {
            assertFalse(verifier.isOfAge(d(2001, 1, 1), d(2019, 12, 31)));
            assertTrue(verifier.isOfAge(d(2001, 1, 1), d(2020, 1, 1)));
        }

        @Test
        @DisplayName("Non-leap birth on Feb 28: 19th birthday is Feb 28")
        void feb28BirthNonLeap() {
            assertFalse(verifier.isOfAge(d(2001, 2, 28), d(2020, 2, 27)));
            assertTrue(verifier.isOfAge(d(2001, 2, 28), d(2020, 2, 28)));
        }

        @Test
        @DisplayName("Feb 28 birth in a leap year: 19th birthday is Feb 28, not Feb 29 or Mar 1")
        void feb28BirthInLeapYear() {
            assertFalse(verifier.isOfAge(d(2004, 2, 28), d(2023, 2, 27)));
            assertTrue(verifier.isOfAge(d(2004, 2, 28), d(2023, 2, 28)));
        }

        @Test
        @DisplayName("Mar 1 birth: 19th birthday is Mar 1")
        void mar1Birth() {
            assertFalse(verifier.isOfAge(d(2001, 3, 1), d(2020, 2, 29)));
            assertTrue(verifier.isOfAge(d(2001, 3, 1), d(2020, 3, 1)));
        }

        @Test
        @DisplayName("Only the day matters, not the number of days elapsed (leap days in between)")
        void calendarBasedNotDayCount() {
            // 19 * 365 days after 2000-06-15 falls before the real birthday
            // because of leap days in between; the guest must not be of age yet.
            LocalDate birth = d(2000, 6, 15);
            LocalDate approx = birth.plusDays(19L * 365);
            assertTrue(approx.isBefore(d(2019, 6, 15)));
            assertFalse(verifier.isOfAge(birth, approx));
        }

        @ParameterizedTest(name = "born {0}, today {1} -> {2}")
        @CsvSource({
                "2000-06-15, 2019-06-15, true",
                "2000-06-15, 2019-06-14, false",
                "2005-07-04, 2024-07-04, true",
                "2005-07-04, 2024-07-03, false",
                "1990-10-10, 2009-10-09, false",
                "1990-10-10, 2009-10-10, true",
                "2007-11-30, 2026-11-30, true",
                "2007-12-01, 2026-11-30, false",
                "2007-12-01, 2026-12-01, true"
        })
        void parameterizedBoundaries(String birth, String today, boolean expected) {
            assertEquals(expected, verifier.isOfAge(LocalDate.parse(birth), LocalDate.parse(today)));
        }
    }

    // ---------------------------------------------------------------
    // R2: February 29 birthdays
    // ---------------------------------------------------------------
    @Nested
    @DisplayName("R2 - February 29 birthdays")
    class LeapDayBirthdays {

        @Test
        @DisplayName("Born 2004-02-29: Feb 28, 2023 is NOT of age (plusYears bug guard)")
        void feb29BornNotOfAgeOnFeb28() {
            assertFalse(verifier.isOfAge(d(2004, 2, 29), d(2023, 2, 28)));
        }

        @Test
        @DisplayName("Born 2004-02-29: Mar 1, 2023 IS of age")
        void feb29BornOfAgeOnMar1() {
            assertTrue(verifier.isOfAge(d(2004, 2, 29), d(2023, 3, 1)));
        }

        @Test
        @DisplayName("Born 2004-02-29: day after Mar 1, 2023 is of age")
        void feb29BornOfAgeAfterMar1() {
            assertTrue(verifier.isOfAge(d(2004, 2, 29), d(2023, 3, 2)));
        }

        @Test
        @DisplayName("Born 2004-02-29: Feb 27, 2023 is not of age")
        void feb29BornNotOfAgeOnFeb27() {
            assertFalse(verifier.isOfAge(d(2004, 2, 29), d(2023, 2, 27)));
        }

        @Test
        @DisplayName("Born 2004-02-29: Feb 29, 2024 (20th year, leap) is of age")
        void feb29BornOfAgeOnLaterLeapDay() {
            assertTrue(verifier.isOfAge(d(2004, 2, 29), d(2024, 2, 29)));
        }

        @Test
        @DisplayName("Born 2004-02-29: a year earlier (Mar 1, 2022) is not of age")
        void feb29BornNotOfAgeAtEighteen() {
            assertFalse(verifier.isOfAge(d(2004, 2, 29), d(2022, 3, 1)));
        }

        @Test
        @DisplayName("Born 2008-02-29: 19th birthday is Mar 1, 2027")
        void feb29Born2008() {
            assertFalse(verifier.isOfAge(d(2008, 2, 29), d(2027, 2, 28)));
            assertTrue(verifier.isOfAge(d(2008, 2, 29), d(2027, 3, 1)));
        }

        @Test
        @DisplayName("Born 2000-02-29 (century leap year): 19th birthday is Mar 1, 2019")
        void feb29Born2000() {
            assertFalse(verifier.isOfAge(d(2000, 2, 29), d(2019, 2, 28)));
            assertTrue(verifier.isOfAge(d(2000, 2, 29), d(2019, 3, 1)));
        }

        @Test
        @DisplayName("Born 1996-02-29: 19th birthday is Mar 1, 2015")
        void feb29Born1996() {
            assertFalse(verifier.isOfAge(d(1996, 2, 29), d(2015, 2, 28)));
            assertTrue(verifier.isOfAge(d(1996, 2, 29), d(2015, 3, 1)));
        }

        @ParameterizedTest(name = "born {0}-02-29: Feb 28 of +19 is false, Mar 1 is true")
        @CsvSource({"1980", "1984", "1988", "1992", "1996", "2000", "2004", "2008", "2012"})
        void feb29BornAcrossYears(int birthYear) {
            LocalDate birth = d(birthYear, 2, 29);
            int y = birthYear + 19;
            assertFalse(verifier.isOfAge(birth, d(y, 2, 28)));
            assertTrue(verifier.isOfAge(birth, d(y, 3, 1)));
        }
    }

    // ---------------------------------------------------------------
    // R3: null arguments
    // ---------------------------------------------------------------
    @Nested
    @DisplayName("R3 - null arguments")
    class NullArguments {

        @Test
        void nullBirthDateThrows() {
            assertThrows(IllegalArgumentException.class,
                    () -> verifier.isOfAge(null, d(2026, 12, 1)));
        }

        @Test
        void nullTodayThrows() {
            assertThrows(IllegalArgumentException.class,
                    () -> verifier.isOfAge(d(2000, 1, 1), null));
        }

        @Test
        void bothNullThrows() {
            assertThrows(IllegalArgumentException.class,
                    () -> verifier.isOfAge(null, null));
        }
    }

    // ---------------------------------------------------------------
    // R4: birth date after today
    // ---------------------------------------------------------------
    @Nested
    @DisplayName("R4 - birth date in the future")
    class FutureBirthDate {

        @Test
        void birthDateOneDayAfterTodayThrows() {
            assertThrows(IllegalArgumentException.class,
                    () -> verifier.isOfAge(d(2026, 12, 2), d(2026, 12, 1)));
        }

        @Test
        void birthDateFarAfterTodayThrows() {
            assertThrows(IllegalArgumentException.class,
                    () -> verifier.isOfAge(d(2050, 1, 1), d(2026, 12, 1)));
        }

        @Test
        void birthDateOneYearAfterTodayThrows() {
            assertThrows(IllegalArgumentException.class,
                    () -> verifier.isOfAge(d(2027, 12, 1), d(2026, 12, 1)));
        }

        @Test
        void birthDateEqualToTodayDoesNotThrow() {
            assertDoesNotThrow(() -> verifier.isOfAge(d(2026, 12, 1), d(2026, 12, 1)));
        }
    }

    // ---------------------------------------------------------------
    // General contract
    // ---------------------------------------------------------------
    @Test
    @DisplayName("Implements AgeVerifier")
    void implementsInterface() {
        assertTrue(new AgeVerifierImpl() instanceof AgeVerifier);
    }

    @Test
    @DisplayName("Repeated calls give the same result (no hidden state)")
    void repeatedCallsAreConsistent() {
        LocalDate birth = d(2004, 2, 29);
        assertFalse(verifier.isOfAge(birth, d(2023, 2, 28)));
        assertTrue(verifier.isOfAge(birth, d(2023, 3, 1)));
        assertFalse(verifier.isOfAge(birth, d(2023, 2, 28)));
    }
}
```
