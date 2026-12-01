public class ParLevelOrderingImpl implements ParLevelOrdering {
    @Override
    public int bottlesToOrder(int onHand, int parLevel, int caseSize) {
        if (onHand < 0 || parLevel < 0) {
            throw new IllegalArgumentException("stock levels must not be negative");
        }
        if (caseSize < 1) {
            throw new IllegalArgumentException("case size must be at least 1");
        }
        if (onHand >= parLevel) {
            return 0;
        }
        int deficit = parLevel - onHand;
        int cases = (deficit + caseSize - 1) / caseSize;
        return cases * caseSize;
    }
}
