public class TipCalculatorImpl implements TipCalculator {
    @Override
    public int tipCents(int billCents, int percent) {
        if (billCents < 0) {
            throw new IllegalArgumentException("bill must not be negative");
        }
        if (percent < 0 || percent > 100) {
            throw new IllegalArgumentException("percent must be between 0 and 100");
        }
        long scaled = (long) billCents * percent;
        return (int) ((scaled + 50) / 100);
    }
}
