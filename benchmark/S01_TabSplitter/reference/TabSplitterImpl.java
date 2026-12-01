public class TabSplitterImpl implements TabSplitter {
    @Override
    public int[] split(int totalCents, int people) {
        if (people < 1) {
            throw new IllegalArgumentException("people must be at least 1");
        }
        if (totalCents < 0) {
            throw new IllegalArgumentException("total must not be negative");
        }
        int base = totalCents / people;
        int leftover = totalCents % people;
        int[] shares = new int[people];
        for (int i = 0; i < people; i++) {
            shares[i] = base + (i < leftover ? 1 : 0);
        }
        return shares;
    }
}
