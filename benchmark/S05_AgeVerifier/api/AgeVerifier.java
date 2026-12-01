import java.time.LocalDate;

/** Checks whether a guest is old enough to be served alcohol in BC (19+). */
public interface AgeVerifier {
    boolean isOfAge(LocalDate birthDate, LocalDate today);
}
