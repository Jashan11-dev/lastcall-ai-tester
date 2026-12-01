Before the code, here is how I worked through the checklist for this specification:

- **Requirements:** every test name starts with R1, R2, R3 or R4.
- **Examples:** the specification gives no worked examples. The one concrete rule ("the 19th birthday itself counts as of age") is tested exactly.
- **Boundaries:** for each 19th birthday I test the day before (`false`), the day itself (`true`) and the day after (`true`). That includes birthdays at the end and start of the year, and the March 1 rule for February 29.
- **R2 note:** a February 29 birthday means the birth year is a leap year, which is even, so the 19th-birthday year is odd and can never be a leap year. In practice R2 always gives **March 1**. I test that for several birth years, plus neighbouring dates (Feb 28 and Mar 1 birthdays, and a `today` that falls on February 29).
- **Invalid input:** each null argument, both null, and a `birthDate` one day after `today` all throw `IllegalArgumentException`. `birthDate == today` is not after `today`, so it is valid and returns `false`.
- **Rounding and state:** these don't apply. The method doesn't round and the class has no state, though I also check that repeated calls give the same result.

```java
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;

import java.time.LocalDate;

import static org.junit.jupiter.api.Assertions.*;

class AgeVerifierTest {

    private final AgeVerifier verifier = new AgeVerifierImpl();

    private static LocalDate d(int y, int m, int day) {
        return LocalDate.of(y, m, day);
    }

    // ---------------- R1: on or after 19th birthday ----------------

    @Test
    @DisplayName("R1: exactly on the 19th birthday is of age")
    void r1_exactly19thBirthday_returnsTrue() {
        assertTrue(verifier.isOfAge(d(2000, 6, 15), d(2019, 6, 15)));
    }

    @Test
    @DisplayName("R1: one day before the 19th birthday is not of age")
    void r1_dayBefore19thBirthday_returnsFalse() {
        assertFalse(verifier.isOfAge(d(2000, 6, 15), d(2019, 6, 14)));
    }

    @Test
    @DisplayName("R1: one day after the 19th birthday is of age")
    void r1_dayAfter19thBirthday_returnsTrue() {
        assertTrue(verifier.isOfAge(d(2000, 6, 15), d(2019, 6, 16)));
    }

    @Test
    @DisplayName("R1: 18th birthday is not of age")
    void r1_exactly18_returnsFalse() {
        assertFalse(verifier.isOfAge(d(2000, 6, 15), d(2018, 6, 15)));
    }

    @Test
    @DisplayName("R1: one month before the 19th birthday is not of age")
    void r1_oneMonthBefore_returnsFalse() {
        assertFalse(verifier.isOfAge(d(2000, 6, 15), d(2019, 5, 15)));
    }

    @Test
    @DisplayName("R1: same calendar year as 19th birthday but birthday not reached yet")
    void r1_sameYearBirthdayNotReached_returnsFalse() {
        assertFalse(verifier.isOfAge(d(2000, 12, 31), d(2019, 1, 1)));
    }

    @Test
    @DisplayName("R1: Dec 31 birthday - day of 19th birthday is of age")
    void r1_dec31Birthday_onBirthday_returnsTrue() {
        assertTrue(verifier.isOfAge(d(2000, 12, 31), d(2019, 12, 31)));
    }

    @Test
    @DisplayName("R1: Dec 31 birthday - day before 19th birthday is not of age")
    void r1_dec31Birthday_dayBefore_returnsFalse() {
        assertFalse(verifier.isOfAge(d(2000, 12, 31), d(2019, 12, 30)));
    }

    @Test
    @DisplayName("R1: Jan 1 birthday - Dec 31 of the previous year is not of age")
    void r1_jan1Birthday_dayBeforeAcrossYear_returnsFalse() {
        assertFalse(verifier.isOfAge(d(2001, 1, 1), d(2019, 12, 31)));
    }

    @Test
    @DisplayName("R1: Jan 1 birthday - 19th birthday is of age")
    void r1_jan1Birthday_onBirthday_returnsTrue() {
        assertTrue(verifier.isOfAge(d(2001, 1, 1), d(2020, 1, 1)));
    }

    @Test
    @DisplayName("R1: much older guest is of age")
    void r1_muchOlder_returnsTrue() {
        assertTrue(verifier.isOfAge(d(1926, 3, 10), d(2026, 12, 1)));
    }

    @Test
    @DisplayName("R1: newborn (birthDate equals today) is not of age and does not throw")
    void r1_birthDateEqualsToday_returnsFalse() {
        assertFalse(verifier.isOfAge(d(2026, 12, 1), d(2026, 12, 1)));
    }

    @Test
    @DisplayName("R1: Feb 28 birthday - 19th birthday on Feb 28 is of age")
    void r1_feb28Birthday_onBirthday_returnsTrue() {
        assertTrue(verifier.isOfAge(d(2004, 2, 28), d(2023, 2, 28)));
    }

    @Test
    @DisplayName("R1: Feb 28 birthday - Feb 27 is not of age")
    void r1_feb28Birthday_dayBefore_returnsFalse() {
        assertFalse(verifier.isOfAge(d(2004, 2, 28), d(2023, 2, 27)));
    }

    @Test
    @DisplayName("R1: Mar 1 birthday - Feb 28 of 19th year is not of age")
    void r1_mar1Birthday_dayBefore_returnsFalse() {
        assertFalse(verifier.isOfAge(d(2004, 3, 1), d(2023, 2, 28)));
    }

    @Test
    @DisplayName("R1: Mar 1 birthday - Mar 1 of 19th year is of age")
    void r1_mar1Birthday_onBirthday_returnsTrue() {
        assertTrue(verifier.isOfAge(d(2004, 3, 1), d(2023, 3, 1)));
    }

    @Test
    @DisplayName("R1: Feb 28 birthday, today is Feb 29 of a leap 19th year - of age")
    void r1_feb28Birthday_todayLeapDay_returnsTrue() {
        assertTrue(verifier.isOfAge(d(2001, 2, 28), d(2020, 2, 29)));
    }

    @Test
    @DisplayName("R1: Mar 1 birthday, today is Feb 29 of a leap 19th year - not of age")
    void r1_mar1Birthday_todayLeapDay_returnsFalse() {
        assertFalse(verifier.isOfAge(d(2001, 3, 1), d(2020, 2, 29)));
    }

    @Test
    @DisplayName("R1: repeated calls with same arguments give same result")
    void r1_repeatedCalls_consistent() {
        assertTrue(verifier.isOfAge(d(2000, 6, 15), d(2019, 6, 15)));
        assertFalse(verifier.isOfAge(d(2000, 6, 15), d(2019, 6, 14)));
        assertTrue(verifier.isOfAge(d(2000, 6, 15), d(2019, 6, 15)));
    }

    @ParameterizedTest(name = "R1: born {0}, today {1} -> {2}")
    @CsvSource({
            "2000-06-15, 2019-06-14, false",
            "2000-06-15, 2019-06-15, true",
            "2000-06-15, 2019-06-16, true",
            "2007-12-01, 2026-11-30, false",
            "2007-12-01, 2026-12-01, true",
            "2007-12-02, 2026-12-01, false"
    })
    void r1_boundaryTable(String birth, String today, boolean expected) {
        assertEquals(expected, verifier.isOfAge(LocalDate.parse(birth), LocalDate.parse(today)));
    }

    // ---------------- R2: Feb 29 birthdays ----------------

    @Test
    @DisplayName("R2: born Feb 29 2004 - 19th birthday is Mar 1 2023 (non-leap) -> of age on Mar 1")
    void r2_leapDayBirth_onMarch1_returnsTrue() {
        assertTrue(verifier.isOfAge(d(2004, 2, 29), d(2023, 3, 1)));
    }

    @Test
    @DisplayName("R2: born Feb 29 2004 - Feb 28 2023 is not of age")
    void r2_leapDayBirth_onFeb28_returnsFalse() {
        assertFalse(verifier.isOfAge(d(2004, 2, 29), d(2023, 2, 28)));
    }

    @Test
    @DisplayName("R2: born Feb 29 2004 - Mar 2 2023 is of age")
    void r2_leapDayBirth_dayAfterMarch1_returnsTrue() {
        assertTrue(verifier.isOfAge(d(2004, 2, 29), d(2023, 3, 2)));
    }

    @Test
    @DisplayName("R2: born Feb 29 2004 - Feb 27 2023 is not of age")
    void r2_leapDayBirth_onFeb27_returnsFalse() {
        assertFalse(verifier.isOfAge(d(2004, 2, 29), d(2023, 2, 27)));
    }

    @Test
    @DisplayName("R2: born Feb 29 2000 - Feb 28 2019 is not of age")
    void r2_leapDayBirth2000_onFeb28_returnsFalse() {
        assertFalse(verifier.isOfAge(d(2000, 2, 29), d(2019, 2, 28)));
    }

    @Test
    @DisplayName("R2: born Feb 29 2000 - Mar 1 2019 is of age")
    void r2_leapDayBirth2000_onMarch1_returnsTrue() {
        assertTrue(verifier.isOfAge(d(2000, 2, 29), d(2019, 3, 1)));
    }

    @Test
    @DisplayName("R2: born Feb 29 1996 - Feb 28 2015 is not of age")
    void r2_leapDayBirth1996_onFeb28_returnsFalse() {
        assertFalse(verifier.isOfAge(d(1996, 2, 29), d(2015, 2, 28)));
    }

    @Test
    @DisplayName("R2: born Feb 29 1996 - Mar 1 2015 is of age")
    void r2_leapDayBirth1996_onMarch1_returnsTrue() {
        assertTrue(verifier.isOfAge(d(1996, 2, 29), d(2015, 3, 1)));
    }

    @Test
    @DisplayName("R2: born Feb 29 2004 - one full year before (Mar 1 2022) is not of age")
    void r2_leapDayBirth_age18_returnsFalse() {
        assertFalse(verifier.isOfAge(d(2004, 2, 29), d(2022, 3, 1)));
    }

    @Test
    @DisplayName("R2: born Feb 29 2004 - later leap day (Feb 29 2024) is of age")
    void r2_leapDayBirth_laterLeapDay_returnsTrue() {
        assertTrue(verifier.isOfAge(d(2004, 2, 29), d(2024, 2, 29)));
    }

    // ---------------- R3: null arguments ----------------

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
                () -> verifier.isOfAge(d(2000, 1, 1), null));
    }

    @Test
    @DisplayName("R3: both arguments null throws IllegalArgumentException")
    void r3_bothNull_throws() {
        assertThrows(IllegalArgumentException.class,
                () -> verifier.isOfAge(null, null));
    }

    // ---------------- R4: birthDate after today ----------------

    @Test
    @DisplayName("R4: birthDate one day after today throws IllegalArgumentException")
    void r4_birthDateOneDayAfterToday_throws() {
        assertThrows(IllegalArgumentException.class,
                () -> verifier.isOfAge(d(2026, 12, 2), d(2026, 12, 1)));
    }

    @Test
    @DisplayName("R4: birthDate years after today throws IllegalArgumentException")
    void r4_birthDateFarFuture_throws() {
        assertThrows(IllegalArgumentException.class,
                () -> verifier.isOfAge(d(2050, 1, 1), d(2026, 12, 1)));
    }

    @Test
    @DisplayName("R4: birthDate equal to today does not throw")
    void r4_birthDateEqualsToday_doesNotThrow() {
        assertDoesNotThrow(() -> verifier.isOfAge(d(2026, 12, 1), d(2026, 12, 1)));
    }

    @Test
    @DisplayName("R4: birthDate one day before today does not throw and is not of age")
    void r4_birthDateOneDayBeforeToday_returnsFalse() {
        assertFalse(verifier.isOfAge(d(2026, 11, 30), d(2026, 12, 1)));
    }
}
```
