/** Settles a blackjack hand. Returns the player's net result in cents. */
public interface BlackjackPayout {
    int netResultCents(int betCents, Outcome outcome);
}
