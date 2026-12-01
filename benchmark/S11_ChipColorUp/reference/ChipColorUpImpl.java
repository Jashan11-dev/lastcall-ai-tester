import java.util.LinkedHashMap;
import java.util.Map;

public class ChipColorUpImpl implements ChipColorUp {
    private static final int[] DENOMINATIONS = {100, 25, 5, 1};

    @Override
    public Map<Integer, Integer> colorUp(int amountDollars) {
        if (amountDollars < 0) {
            throw new IllegalArgumentException("amount must not be negative");
        }
        Map<Integer, Integer> chips = new LinkedHashMap<>();
        int remaining = amountDollars;
        for (int d : DENOMINATIONS) {
            int count = remaining / d;
            chips.put(d, count);
            remaining -= count * d;
        }
        return chips;
    }
}
