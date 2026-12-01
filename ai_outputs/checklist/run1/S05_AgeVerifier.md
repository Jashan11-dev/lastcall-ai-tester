Here is the JUnit 5 test class for `AgeVerifierImpl`. I worked out every expected value by hand from the specification.

How the checklist items apply:

- **Requirements:** every test name starts with its requirement ID (R1 to R4).
- **Examples:** the specification has no worked examples. Its explicit statement that "the 19th birthday itself counts" is tested exactly.
- **Boundaries:** for each 19th birthday the tests check the day before (false), the day itself (true) and the day after (true). That includes a birthday on January 1, where the day before falls in the previous year.
- **R2 (February 29):** a February 29 birth year is a leap year. Leap years are divisible by 4, and 19 is odd, so the 19th-birthday year can never be a leap year. That means the "leap-year" branch of R2 can never apply, and the 19th birthday of a February 29 guest is always March 1. The tests target exactly that: February 28 of the 19th year must be `false`. A naive `birthDate.plusYears(19)` gives February 28, so it would wrongly return `true`. March 1 must be `true`.
- **Invalid input:** null `birthDate`, null `today`, both null, and `birthDate` after `today` (one day after and far after). Each uses `assertThrows(IllegalArgumentException.class, ...)`.
- **Special values:** `birthDate` equal to `today` (age zero) is not after `today`, so it must return `false` and must not throw. There is also a very old guest.
- **Rounding / state:** these don't apply. The method is stateless and does no rounding. One test checks that calling it twice gives the same result.

```java
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

import java.time.LocalDate;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

class AgeVerifierTest {

    private final AgeVerifier verifier = new AgeVerifierImpl();

    private static LocalDate d(int year, int month, int day) {
        return LocalDate.of(year, month, day);
    }

    // ------------------------------------------------------------------
    // R1: true on or after the 19th birthday, false before it
    // ------------------------------------------------------------------

    @Test
    @DisplayName("R1: exactly on the 19th birthday is of age")
    void r1_onNineteenthBirthday_returnsTrue() {
        assertTrue(verifier.isOfAge(d(2000, 6, 15), d(2019, 6, 15)));
    }

    @Test
    @DisplayName("R1: one day before the 19th birthday is not of age")
    void r1_oneDayBeforeNineteenthBirthday_returnsFalse() {
        assertFalse(verifier.isOfAge(d(2000, 6, 15), d(2019, 6, 14)));
    }

    @Test
    @DisplayName("R1: one day after the 19th birthday is of age")
    void r1_oneDayAfterNineteenthBirthday_returnsTrue() {
        assertTrue(verifier.isOfAge(d(2000, 6, 15), d(2019, 6, 16)));
    }

    @Test
    @DisplayName("R1: same month and day one year early (18th birthday) is not of age")
    void r1_eighteenthBirthday_returnsFalse() {
        assertFalse(verifier.isOfAge(d(2000, 6, 15), d(2018, 6, 15)));
    }

    @Test
    @DisplayName("R1: one month before the 19th birthday in the same year is not of age")
    void r1_earlierMonthInNineteenthYear_returnsFalse() {
        assertFalse(verifier.isOfAge(d(2000, 6, 15), d(2019, 5, 15)));
    }

    @Test
    @DisplayName("R1: later month in the 18th year (year difference 19 not reached) is not of age")
    void r1_yearDifferenceEighteen_returnsFalse() {
        assertFalse(verifier.isOfAge(d(2000, 6, 15), d(2018, 12, 31)));
    }

    @Test
    @DisplayName("R1: birthday on Jan 1 - Dec 31 of previous year is not of age")
    void r1_januaryFirstBirthday_dayBeforeIsPreviousYear_returnsFalse() {
        assertFalse(verifier.isOfAge(d(2000, 1, 1), d(2018, 12, 31)));
    }

    @Test
    @DisplayName("R1: birthday on Jan 1 - exactly Jan 1 of 19th year is of age")
    void r1_januaryFirstBirthday_onBirthday_returnsTrue() {
        assertTrue(verifier.isOfAge(d(2000, 1, 1), d(2019, 1, 1)));
    }

    @Test
    @DisplayName("R1: birthday on Dec 31 - Dec 30 of 19th year is not of age")
    void r1_decemberThirtyFirstBirthday_dayBefore_returnsFalse() {
        assertFalse(verifier.isOfAge(d(2000, 12, 31), d(2019, 12, 30)));
    }

    @Test
    @DisplayName("R1: birthday on Dec 31 - exactly Dec 31 of 19th year is of age")
    void r1_decemberThirtyFirstBirthday_onBirthday_returnsTrue() {
        assertTrue(verifier.isOfAge(d(2000, 12, 31), d(2019, 12, 31)));
    }

    @Test
    @DisplayName("R1: birthday on Dec 31 - Jan 1 of the following year is of age")
    void r1_decemberThirtyFirstBirthday_dayAfterCrossesYear_returnsTrue() {
        assertTrue(verifier.isOfAge(d(2000, 12, 31), d(2020, 1, 1)));
    }

    @Test
    @DisplayName("R1: Feb 28 birthday in a leap birth year - 19th birthday is Feb 28")
    void r1_februaryTwentyEighthBirthday_onBirthday_returnsTrue() {
        assertTrue(verifier.isOfAge(d(2000, 2, 28), d(2019, 2, 28)));
    }

    @Test
    @DisplayName("R1: Feb 28 birthday - Feb 27 of 19th year is not of age")
    void r1_februaryTwentyEighthBirthday_dayBefore_returnsFalse() {
        assertFalse(verifier.isOfAge(d(2000, 2, 28), d(2019, 2, 27)));
    }

    @Test
    @DisplayName("R1: Feb 28 birthday whose 19th year is a leap year - Feb 28 is of age (not Feb 29)")
    void r1_februaryTwentyEighthBirthday_nineteenthYearLeap_onFeb28_returnsTrue() {
        // Born 2001-02-28; 2020 is a leap year, but the birthday is still Feb 28.
        assertTrue(verifier.isOfAge(d(2001, 2, 28), d(2020, 2, 28)));
    }

    @Test
    @DisplayName("R1: Feb 28 birthday whose 19th year is a leap year - Feb 27 is not of age")
    void r1_februaryTwentyEighthBirthday_nineteenthYearLeap_onFeb27_returnsFalse() {
        assertFalse(verifier.isOfAge(d(2001, 2, 28), d(2020, 2, 27)));
    }

    @Test
    @DisplayName("R1: Mar 1 birthday - Feb 28 of 19th year is not of age")
    void r1_marchFirstBirthday_dayBefore_returnsFalse() {
        assertFalse(verifier.isOfAge(d(2000, 3, 1), d(2019, 2, 28)));
    }

    @Test
    @DisplayName("R1: Mar 1 birthday - Mar 1 of 19th year is of age")
    void r1_marchFirstBirthday_onBirthday_returnsTrue() {
        assertTrue(verifier.isOfAge(d(2000, 3, 1), d(2019, 3, 1)));
    }

    @Test
    @DisplayName("R1: Mar 1 birthday with leap 19th year - Feb 29 of 19th year is not of age")
    void r1_marchFirstBirthday_leapNineteenthYear_onFeb29_returnsFalse() {
        // Born 2001-03-01; 19th birthday 2020-03-01; 2020-02-29 is the day before.
        assertFalse(verifier.isOfAge(d(2001, 3, 1), d(2020, 2, 29)));
    }

    @Test
    @DisplayName("R1: much older guest is of age")
    void r1_muchOlderGuest_returnsTrue() {
        assertTrue(verifier.isOfAge(d(1950, 7, 4), d(2026, 12, 1)));
    }

    @Test
    @DisplayName("R1: very old guest (over a century) is of age")
    void r1_veryOldGuest_returnsTrue() {
        assertTrue(verifier.isOfAge(d(1900, 1, 1), d(2026, 12, 1)));
    }

    @Test
    @DisplayName("R1: young child is not of age")
    void r1_youngChild_returnsFalse() {
        assertFalse(verifier.isOfAge(d(2020, 5, 10), d(2026, 12, 1)));
    }

    @Test
    @DisplayName("R1: age zero (born today) is not of age and does not throw")
    void r1_bornToday_returnsFalse() {
        assertFalse(verifier.isOfAge(d(2026, 12, 1), d(2026, 12, 1)));
    }

    @Test
    @DisplayName("R1: repeated calls with same arguments give the same result")
    void r1_repeatedCalls_areConsistent() {
        boolean first = verifier.isOfAge(d(2000, 6, 15), d(2019, 6, 15));
        boolean second = verifier.isOfAge(d(2000, 6, 15), d(2019, 6, 15));
        assertTrue(first);
        assertEquals(first, second);
        assertFalse(verifier.isOfAge(d(2000, 6, 15), d(2019, 6, 14)));
        assertTrue(verifier.isOfAge(d(2000, 6, 15), d(2019, 6, 15)));
    }

    // ------------------------------------------------------------------
    // R2: Feb 29 birthdays -> 19th birthday on Mar 1 in a non-leap year
    // (birth year is leap, birth year + 19 is never leap, so it is always Mar 1)
    // ------------------------------------------------------------------

    @Test
    @DisplayName("R2: born Feb 29 2000 - Feb 28 2019 is NOT of age (birthday is Mar 1)")
    void r2_bornFeb29_onFeb28OfNonLeapNineteenthYear_returnsFalse() {
        assertFalse(verifier.isOfAge(d(2000, 2, 29), d(2019, 2, 28)));
    }

    @Test
    @DisplayName("R2: born Feb 29 2000 - Mar 1 2019 is of age")
    void r2_bornFeb29_onMar1OfNonLeapNineteenthYear_returnsTrue() {
        assertTrue(verifier.isOfAge(d(2000, 2, 29), d(2019, 3, 1)));
    }

    @Test
    @DisplayName("R2: born Feb 29 2000 - Mar 2 2019 is of age")
    void r2_bornFeb29_onMar2OfNonLeapNineteenthYear_returnsTrue() {
        assertTrue(verifier.isOfAge(d(2000, 2, 29), d(2019, 3, 2)));
    }

    @Test
    @DisplayName("R2: born Feb 29 2000 - Feb 27 2019 is not of age")
    void r2_bornFeb29_onFeb27OfNineteenthYear_returnsFalse() {
        assertFalse(verifier.isOfAge(d(2000, 2, 29), d(2019, 2, 27)));
    }

    @Test
    @DisplayName("R2: born Feb 29 1996 - Feb 28 2015 is not of age")
    void r2_bornFeb29_1996_onFeb28_2015_returnsFalse() {
        assertFalse(verifier.isOfAge(d(1996, 2, 29), d(2015, 2, 28)));
    }

    @Test
    @DisplayName("R2: born Feb 29 1996 - Mar 1 2015 is of age")
    void r2_bornFeb29_1996_onMar1_2015_returnsTrue() {
        assertTrue(verifier.isOfAge(d(1996, 2, 29), d(2015, 3, 1)));
    }

    @Test
    @DisplayName("R2: born Feb 29 2004 - Feb 28 2023 is not of age")
    void r2_bornFeb29_2004_onFeb28_2023_returnsFalse() {
        assertFalse(verifier.isOfAge(d(2004, 2, 29), d(2023, 2, 28)));
    }

    @Test
    @DisplayName("R2: born Feb 29 2004 - Mar 1 2023 is of age")
    void r2_bornFeb29_2004_onMar1_2023_returnsTrue() {
        assertTrue(verifier.isOfAge(d(2004, 2, 29), d(2023, 3, 1)));
    }

    @Test
    @DisplayName("R2: born Feb 29 2000 - Mar 1 2018 (18th year) is not of age")
    void r2_bornFeb29_onMar1OfEighteenthYear_returnsFalse() {
        assertFalse(verifier.isOfAge(d(2000, 2, 29), d(2018, 3, 1)));
    }

    @Test
    @DisplayName("R2: born Feb 29 2000 - Feb 29 2020 (after 19th birthday) is of age")
    void r2_bornFeb29_onFeb29AfterNineteenthBirthday_returnsTrue() {
        assertTrue(verifier.isOfAge(d(2000, 2, 29), d(2020, 2, 29)));
    }

    // ------------------------------------------------------------------
    // R3: null arguments -> IllegalArgumentException
    // ------------------------------------------------------------------

    @Test
    @DisplayName("R3: null birthDate throws IllegalArgumentException")
    void r3_nullBirthDate_throws() {
        assertThrows(IllegalArgumentException.class,
                () -> verifier.isOfAge(null, d(2026, 12, 1)));
    }

    @Test
    @DisplayName("R3: null today throws IllegalArgumentException")
    void r3_nullToday_throws() {
        assertThrows(IllegalArgumentException.class,
                () -> verifier.isOfAge(d(2000, 6, 15), null));
    }

    @Test
    @DisplayName("R3: both arguments null throws IllegalArgumentException")
    void r3_bothNull_throws() {
        assertThrows(IllegalArgumentException.class,
                () -> verifier.isOfAge(null, null));
    }

    // ------------------------------------------------------------------
    // R4: birthDate after today -> IllegalArgumentException
    // ------------------------------------------------------------------

    @Test
    @DisplayName("R4: birthDate one day after today throws IllegalArgumentException")
    void r4_birthDateOneDayAfterToday_throws() {
        assertThrows(IllegalArgumentException.class,
                () -> verifier.isOfAge(d(2026, 12, 2), d(2026, 12, 1)));
    }

    @Test
    @DisplayName("R4: birthDate far in the future throws IllegalArgumentException")
    void r4_birthDateFarAfterToday_throws() {
        assertThrows(IllegalArgumentException.class,
                () -> verifier.isOfAge(d(2050, 1, 1), d(2026, 12, 1)));
    }

    @Test
    @DisplayName("R4: birthDate one day after today across a year boundary throws")
    void r4_birthDateNextYearDayAfter_throws() {
        assertThrows(IllegalArgumentException.class,
                () -> verifier.isOfAge(d(2027, 1, 1), d(2026, 12, 31)));
    }

    @Test
    @DisplayName("R4: birthDate equal to today does not throw (boundary, returns false)")
    void r4_birthDateEqualsToday_doesNotThrow() {
        assertFalse(verifier.isOfAge(d(2019, 6, 15), d(2019, 6, 15)));
    }

    @Test
    @DisplayName("R4: birthDate one day before today does not throw (returns false)")
    void r4_birthDateOneDayBeforeToday_doesNotThrow() {
        assertFalse(verifier.isOfAge(d(2026, 11, 30), d(2026, 12, 1)));
    }
}
```
