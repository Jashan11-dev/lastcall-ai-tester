public class DrinkTaxCalculatorImpl implements DrinkTaxCalculator {
    @Override
    public int totalCents(int subtotalCents, boolean alcoholic) {
        if (subtotalCents < 0) {
            throw new IllegalArgumentException("subtotal must not be negative");
        }
        int gst = roundHalfUp(subtotalCents * 5L, 100);
        int pst = alcoholic ? roundHalfUp(subtotalCents * 10L, 100) : 0;
        return subtotalCents + gst + pst;
    }

    private static int roundHalfUp(long numerator, long denominator) {
        return (int) ((numerator + denominator / 2) / denominator);
    }
}
