public class VenueCapacityImpl implements VenueCapacity {
    private final int maxCapacity;
    private int current;

    public VenueCapacityImpl(int maxCapacity) {
        if (maxCapacity < 1) {
            throw new IllegalArgumentException("capacity must be at least 1");
        }
        this.maxCapacity = maxCapacity;
    }

    @Override
    public boolean admit() {
        if (current < maxCapacity) {
            current++;
            return true;
        }
        return false;
    }

    @Override
    public void leave() {
        if (current == 0) {
            throw new IllegalStateException("nobody inside");
        }
        current--;
    }

    @Override
    public int currentCount() {
        return current;
    }

    @Override
    public int remaining() {
        return maxCapacity - current;
    }
}
