public class LastCallPolicyImpl implements LastCallPolicy {
    @Override
    public ServiceStatus statusAt(int hour, int minute) {
        if (hour < 0 || hour > 23 || minute < 0 || minute > 59) {
            throw new IllegalArgumentException("invalid time");
        }
        int m = hour * 60 + minute;
        if (m >= 11 * 60) {
            return ServiceStatus.OPEN;
        }
        if (m < 30) return ServiceStatus.OPEN;
        if (m < 60) {
            return ServiceStatus.LAST_CALL;
        }
        return ServiceStatus.CLOSED;
    }
}
