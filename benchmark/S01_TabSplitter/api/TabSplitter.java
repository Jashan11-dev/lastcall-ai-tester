/** Splits a bar tab evenly between people. Amounts are in cents. */
public interface TabSplitter {
    int[] split(int totalCents, int people);
}
