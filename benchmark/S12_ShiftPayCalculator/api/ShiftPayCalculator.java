/** Calculates gross pay for one shift with BC daily overtime. Money in cents, time in minutes. */
public interface ShiftPayCalculator {
    int grossPayCents(int hourlyRateCents, int minutesWorked);
}
