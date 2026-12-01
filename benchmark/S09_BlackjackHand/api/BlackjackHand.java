import java.util.List;

/** Scores blackjack hands given card ranks such as "A", "7", "K". */
public interface BlackjackHand {
    int handValue(List<String> cards);
    boolean isBlackjack(List<String> cards);
}
