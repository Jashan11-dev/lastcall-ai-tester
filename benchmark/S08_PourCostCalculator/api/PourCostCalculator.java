/** Calculates the cost of one pour from a bottle. Money in cents, volume in millilitres. */
public interface PourCostCalculator {
    int costPerPourCents(int bottleCostCents, int bottleMl, int pourMl);
}
