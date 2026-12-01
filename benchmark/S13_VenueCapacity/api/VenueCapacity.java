/** Counts guests inside a venue with a fixed maximum capacity. */
public interface VenueCapacity {
    boolean admit();
    void leave();
    int currentCount();
    int remaining();
}
