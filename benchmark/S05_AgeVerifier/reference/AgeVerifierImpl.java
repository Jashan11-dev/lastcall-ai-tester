import java.time.LocalDate;
import java.time.Year;

public class AgeVerifierImpl implements AgeVerifier {
    @Override
    public boolean isOfAge(LocalDate birthDate, LocalDate today) {
        if (birthDate == null || today == null) {
            throw new IllegalArgumentException("dates must not be null");
        }
        if (birthDate.isAfter(today)) {
            throw new IllegalArgumentException("birth date is in the future");
        }
        LocalDate nineteenth;
        if (birthDate.getMonthValue() == 2 && birthDate.getDayOfMonth() == 29) {
            int year = birthDate.getYear() + 19;
            nineteenth = Year.isLeap(year) ? LocalDate.of(year, 2, 29) : LocalDate.of(year, 3, 1);
        } else {
            nineteenth = birthDate.plusYears(19);
        }
        return !today.isBefore(nineteenth);
    }
}
