import java.util.List;

public class BlackjackHandImpl implements BlackjackHand {
    @Override
    public int handValue(List<String> cards) {
        if (cards == null) {
            throw new IllegalArgumentException("cards must not be null");
        }
        int total = 0;
        int softAces = 0;
        for (String card : cards) {
            int value = rankValue(card);
            if (value == 11) {
                softAces++;
            }
            total += value;
        }
        while (total > 21 && softAces > 0) {
            total -= 10;
            softAces--;
        }
        return total;
    }

    @Override
    public boolean isBlackjack(List<String> cards) {
        int value = handValue(cards);
        return cards.size() == 2 && value == 21;
    }

    private static int rankValue(String card) {
        if (card == null) {
            throw new IllegalArgumentException("card must not be null");
        }
        switch (card) {
            case "A":
                return 11;
            case "J":
            case "Q":
            case "K":
                return 10;
            default:
                try {
                    int n = Integer.parseInt(card);
                    if (n >= 2 && n <= 10) {
                        return n;
                    }
                } catch (NumberFormatException ignored) {
                    // fall through to the exception below
                }
                throw new IllegalArgumentException("unknown rank: " + card);
        }
    }
}
