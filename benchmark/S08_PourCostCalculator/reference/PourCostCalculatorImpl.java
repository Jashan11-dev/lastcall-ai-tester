public class PourCostCalculatorImpl implements PourCostCalculator {
    @Override
    public int costPerPourCents(int bottleCostCents, int bottleMl, int pourMl) {
        if (bottleCostCents <= 0 || bottleMl <= 0 || pourMl <= 0) {
            throw new IllegalArgumentException("arguments must be positive");
        }
        if (pourMl > bottleMl) {
            throw new IllegalArgumentException("pour larger than bottle");
        }
        long numerator = (long) bottleCostCents * pourMl;
        return (int) ((numerator * 2 + bottleMl) / (2L * bottleMl));
    }
}
