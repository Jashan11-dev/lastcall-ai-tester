public class HappyHourPricerImpl implements HappyHourPricer {
    @Override
    public int priceCents(int regularCents, int hour, int minute) {
        if (regularCents < 0) {
            throw new IllegalArgumentException("price must not be negative");
        }
        if (hour < 0 || hour > 23 || minute < 0 || minute > 59) {
            throw new IllegalArgumentException("invalid time");
        }
        int minuteOfDay = hour * 60 + minute;
        boolean happyHour = minuteOfDay >= 15 * 60 && minuteOfDay < 18 * 60;
        if (!happyHour) {
            return regularCents;
        }
        int discount = regularCents * 25 / 100;
        return regularCents - discount;
    }
}
