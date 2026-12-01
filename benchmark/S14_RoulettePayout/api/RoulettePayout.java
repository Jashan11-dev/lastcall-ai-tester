/** Settles a single-zero roulette bet. Returns the player's net result in cents. */
public interface RoulettePayout {
    int netResultCents(BetType type, int pickedNumber, int winningNumber, int betCents);
}
