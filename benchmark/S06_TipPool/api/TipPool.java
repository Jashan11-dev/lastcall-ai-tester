import java.util.Map;

/** Shares a tip pool between employees in proportion to minutes worked. Amounts are in cents. */
public interface TipPool {
    Map<String, Integer> distribute(int poolCents, Map<String, Integer> minutesWorked);
}
