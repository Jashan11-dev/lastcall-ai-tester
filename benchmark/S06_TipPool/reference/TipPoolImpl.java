import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;

public class TipPoolImpl implements TipPool {
    @Override
    public Map<String, Integer> distribute(int poolCents, Map<String, Integer> minutesWorked) {
        if (poolCents < 0) {
            throw new IllegalArgumentException("pool must not be negative");
        }
        if (minutesWorked == null || minutesWorked.isEmpty()) {
            throw new IllegalArgumentException("no employees");
        }
        long totalMinutes = 0;
        for (Integer minutes : minutesWorked.values()) {
            if (minutes == null || minutes < 0) {
                throw new IllegalArgumentException("minutes must not be negative");
            }
            totalMinutes += minutes;
        }
        if (totalMinutes == 0) {
            throw new IllegalArgumentException("total minutes must be positive");
        }
        Map<String, Integer> shares = new TreeMap<>();
        Map<String, Long> remainders = new TreeMap<>();
        int allocated = 0;
        for (Map.Entry<String, Integer> e : minutesWorked.entrySet()) {
            long scaled = (long) poolCents * e.getValue();
            int share = (int) (scaled / totalMinutes);
            shares.put(e.getKey(), share);
            remainders.put(e.getKey(), scaled % totalMinutes);
            allocated += share;
        }
        int leftover = poolCents - allocated;
        List<String> order = new ArrayList<>(remainders.keySet());
        order.sort((a, b) -> {
            int cmp = Long.compare(remainders.get(b), remainders.get(a));
            return cmp != 0 ? cmp : a.compareTo(b);
        });
        for (int i = 0; i < leftover; i++) {
            String name = order.get(i);
            shares.put(name, shares.get(name) + 1);
        }
        return shares;
    }
}
