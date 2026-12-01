package org.junit.jupiter.api;

import java.util.Arrays;
import java.util.Objects;
import org.junit.jupiter.api.function.Executable;

public final class Assertions {
    private Assertions() {}

    private static void check(boolean ok, String msg) { if (!ok) throw new AssertionError(msg); }

    public static void assertEquals(long expected, long actual) { assertEquals(expected, actual, null); }
    public static void assertEquals(long expected, long actual, String m) {
        check(expected == actual, (m == null ? "" : m + " ==> ") + "expected: <" + expected + "> but was: <" + actual + ">");
    }
    public static void assertEquals(double expected, double actual, double delta) {
        check(Math.abs(expected - actual) <= delta, "expected: <" + expected + "> but was: <" + actual + ">");
    }
    public static void assertEquals(Object expected, Object actual) { assertEquals(expected, actual, null); }
    public static void assertEquals(Object expected, Object actual, String m) {
        check(Objects.equals(expected, actual), (m == null ? "" : m + " ==> ") + "expected: <" + expected + "> but was: <" + actual + ">");
    }
    public static void assertArrayEquals(int[] expected, int[] actual) {
        check(Arrays.equals(expected, actual), "expected: " + Arrays.toString(expected) + " but was: " + Arrays.toString(actual));
    }
    public static void assertTrue(boolean c) { check(c, "expected: <true> but was: <false>"); }
    public static void assertTrue(boolean c, String m) { check(c, m); }
    public static void assertFalse(boolean c) { check(!c, "expected: <false> but was: <true>"); }
    public static void assertFalse(boolean c, String m) { check(!c, m); }
    public static void assertNull(Object o) { check(o == null, "expected: <null> but was: <" + o + ">"); }
    public static void assertNotNull(Object o) { check(o != null, "expected: not <null>"); }
    public static void fail(String m) { throw new AssertionError(m); }

    public static <T extends Throwable> T assertThrows(Class<T> type, Executable e) {
        try {
            e.execute();
        } catch (Throwable t) {
            if (type.isInstance(t)) return type.cast(t);
            throw new AssertionError("Unexpected exception type thrown, expected: <" + type.getName() + "> but was: <" + t.getClass().getName() + ">");
        }
        throw new AssertionError("Expected " + type.getName() + " to be thrown, but nothing was thrown.");
    }
}
