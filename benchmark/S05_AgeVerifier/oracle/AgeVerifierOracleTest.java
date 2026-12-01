import java.time.LocalDate;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class AgeVerifierOracleTest {
    private final AgeVerifier v = new AgeVerifierImpl();

    @Test void onBirthday() { assertTrue(v.isOfAge(LocalDate.of(2000, 6, 15), LocalDate.of(2019, 6, 15))); }
    @Test void dayBefore() { assertFalse(v.isOfAge(LocalDate.of(2000, 6, 15), LocalDate.of(2019, 6, 14))); }
    @Test void dayAfter() { assertTrue(v.isOfAge(LocalDate.of(2000, 6, 15), LocalDate.of(2019, 6, 16))); }
    @Test void eighteenIsNotEnough() { assertFalse(v.isOfAge(LocalDate.of(2007, 6, 15), LocalDate.of(2025, 6, 15))); }
    @Test void leapBirthdayNotYetOnFeb28() { assertFalse(v.isOfAge(LocalDate.of(2004, 2, 29), LocalDate.of(2023, 2, 28))); }
    @Test void leapBirthdayOnMar1() { assertTrue(v.isOfAge(LocalDate.of(2004, 2, 29), LocalDate.of(2023, 3, 1))); }
    @Test void nullRejected() { assertThrows(IllegalArgumentException.class, () -> v.isOfAge(null, LocalDate.of(2020, 1, 1))); }
    @Test void futureBirthRejected() { assertThrows(IllegalArgumentException.class, () -> v.isOfAge(LocalDate.of(2030, 1, 1), LocalDate.of(2020, 1, 1))); }
}
