import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class TabSplitterOracleTest {
    private final TabSplitter s = new TabSplitterImpl();

    @Test void evenSplit() { assertArrayEquals(new int[]{500, 500}, s.split(1000, 2)); }
    @Test void leftoverGoesToFirstPersons() { assertArrayEquals(new int[]{334, 333, 333}, s.split(1000, 3)); }
    @Test void zeroTotal() { assertArrayEquals(new int[]{0, 0, 0}, s.split(0, 3)); }
    @Test void singlePerson() { assertArrayEquals(new int[]{999}, s.split(999, 1)); }
    @Test void zeroPeopleRejected() { assertThrows(IllegalArgumentException.class, () -> s.split(100, 0)); }
    @Test void negativeTotalRejected() { assertThrows(IllegalArgumentException.class, () -> s.split(-1, 2)); }
}
