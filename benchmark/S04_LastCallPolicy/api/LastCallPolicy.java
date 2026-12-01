/** Decides liquor service status for a time of day. */
public interface LastCallPolicy {
    ServiceStatus statusAt(int hour, int minute);
}
