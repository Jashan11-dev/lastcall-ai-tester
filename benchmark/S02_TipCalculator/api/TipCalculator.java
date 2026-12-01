/** Calculates a tip on a bill. Amounts are in cents. */
public interface TipCalculator {
    int tipCents(int billCents, int percent);
}
