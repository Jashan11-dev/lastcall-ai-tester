public class ShiftPayCalculatorImpl implements ShiftPayCalculator {
    @Override
    public int grossPayCents(int hourlyRateCents, int minutesWorked) {
        if (hourlyRateCents <= 0) {
            throw new IllegalArgumentException("rate must be positive");
        }
        if (minutesWorked < 0 || minutesWorked > 1440) {
            throw new IllegalArgumentException("minutes must be 0-1440");
        }
        int regular = Math.min(minutesWorked, 480);
        int overtime = Math.max(0, Math.min(minutesWorked, 720) - 480);
        int doubleTime = Math.max(0, minutesWorked - 720);
        // weights are in half-rates: regular 2, overtime 3, double time 4; divide by 60 min * 2
        long numerator = (long) hourlyRateCents * (2L * regular + 3L * overtime + 4L * doubleTime);
        return (int) ((numerator + 60) / 120);
    }
}
