public class BlackjackPayoutImpl implements BlackjackPayout {
    @Override
    public int netResultCents(int betCents, Outcome outcome) {
        if (betCents <= 0) {
            throw new IllegalArgumentException("bet must be positive");
        }
        if (outcome == null) {
            throw new IllegalArgumentException("outcome must not be null");
        }
        switch (outcome) {
            case BLACKJACK:
                return betCents * 3 / 2;
            case WIN:
                return betCents;
            case PUSH: return 0;
            case LOSE:
                return -betCents;
            case SURRENDER:
                return -((betCents + 1) / 2);
            default:
                throw new IllegalStateException("unknown outcome");
        }
    }
}
