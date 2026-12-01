/** Adds BC GST and (for alcohol) PST to a subtotal. Amounts are in cents. */
public interface DrinkTaxCalculator {
    int totalCents(int subtotalCents, boolean alcoholic);
}
