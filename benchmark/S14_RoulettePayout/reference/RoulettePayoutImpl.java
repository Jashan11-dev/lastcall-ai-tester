import java.util.Set;

public class RoulettePayoutImpl implements RoulettePayout {
    private static final Set<Integer> RED =
            Set.of(1, 3, 5, 7, 9, 12, 14, 16, 18, 19, 21, 23, 25, 27, 30, 32, 34, 36);

    @Override
    public int netResultCents(BetType type, int pickedNumber, int winningNumber, int betCents) {
        if (type == null) {
            throw new IllegalArgumentException("bet type must not be null");
        }
        if (winningNumber < 0 || winningNumber > 36) {
            throw new IllegalArgumentException("winning number must be 0-36");
        }
        if (betCents <= 0) {
            throw new IllegalArgumentException("bet must be positive");
        }
        boolean win;
        switch (type) {
            case STRAIGHT:
                if (pickedNumber < 0 || pickedNumber > 36) {
                    throw new IllegalArgumentException("picked number must be 0-36");
                }
                return winningNumber == pickedNumber ? betCents * 35 : -betCents;
            case RED:
                win = winningNumber != 0 && RED.contains(winningNumber);
                break;
            case BLACK:
                win = winningNumber != 0 && !RED.contains(winningNumber);
                break;
            case EVEN:
                win = winningNumber != 0 && winningNumber % 2 == 0;
                break;
            case ODD:
                win = winningNumber % 2 == 1;
                break;
            default:
                throw new IllegalStateException("unknown bet type");
        }
        return win ? betCents : -betCents;
    }
}
