/** Prices a drink depending on whether it is happy hour. Amounts are in cents. */
public interface HappyHourPricer {
    int priceCents(int regularCents, int hour, int minute);
}
