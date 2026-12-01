import java.util.Map;

/** Converts a dollar amount into the fewest casino chips ($100, $25, $5, $1). */
public interface ChipColorUp {
    Map<Integer, Integer> colorUp(int amountDollars);
}
