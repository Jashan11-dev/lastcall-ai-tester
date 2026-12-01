import java.lang.reflect.*;
import java.net.*;
import java.nio.file.*;
import java.time.LocalDate;
import java.util.*;

/**
 * Differential fuzzer: runs the reference and a mutant implementation on the same random inputs
 * and reports the first input where results (return value or exception type) differ.
 * Usage: java EquivalenceFuzzer <spec> <refClassesDir> <mutantClassesDir> <iterations>
 */
public class EquivalenceFuzzer {
    static Random rnd = new Random(42);

    public static void main(String[] a) throws Exception {
        String spec = a[0];
        ClassLoader ref = new URLClassLoader(new URL[]{Paths.get(a[1]).toUri().toURL()}, null);
        ClassLoader mut = new URLClassLoader(new URL[]{Paths.get(a[2]).toUri().toURL()}, null);
        int n = Integer.parseInt(a[3]);
        for (int i = 0; i < n; i++) {
            Object[] args = input(spec);
            String r = call(ref, spec, args), m = call(mut, spec, args);
            if (!r.equals(m)) {
                System.out.println("DIFFERENT input=" + Arrays.deepToString(args) + " ref=" + r + " mutant=" + m);
                return;
            }
        }
        System.out.println("NO DIFFERENCE in " + n + " random inputs");
    }

    static int pick(int... v) { return v[rnd.nextInt(v.length)]; }

    static Object[] input(String spec) {
        switch (spec) {
            case "S05_AgeVerifier": {
                // bias heavily toward Feb 29 births and dates around birthdays
                int by = 1880 + rnd.nextInt(240);
                LocalDate b = (rnd.nextInt(3) == 0 && java.time.Year.isLeap(by)) ? LocalDate.of(by, 2, 29)
                        : LocalDate.of(by, 1 + rnd.nextInt(12), 1 + rnd.nextInt(28));
                LocalDate t = b.plusYears(17 + rnd.nextInt(4)).plusDays(rnd.nextInt(800) - 400);
                if (rnd.nextInt(20) == 0) t = b.minusDays(1);
                return new Object[]{b, t};
            }
            case "S06_TipPool": {
                Map<String, Integer> m = new HashMap<>();
                int k = 1 + rnd.nextInt(rnd.nextInt(4) == 0 ? 40 : 6);
                for (int i = 0; i < k; i++) m.put("E" + (char) ('A' + rnd.nextInt(26)) + rnd.nextInt(50), rnd.nextInt(5) == 0 ? 0 : rnd.nextInt(600));
                return new Object[]{rnd.nextInt(100000), m};
            }
            case "S08_PourCostCalculator":
                return new Object[]{pick(-1, 0, 1, 5) + rnd.nextInt(10000), pick(-1, 0, 1, 750, 1000) + rnd.nextInt(3), pick(-1, 0, 1, 30, 45, 750, 1001)};
            case "S12_ShiftPayCalculator":
                return new Object[]{pick(-1, 0) + 1 + rnd.nextInt(100000), rnd.nextInt(1500) - 30};
            case "S15_ParLevelOrdering":
                return new Object[]{rnd.nextInt(60) - 2, rnd.nextInt(60) - 2, rnd.nextInt(14) - 1};
            default: throw new IllegalArgumentException(spec);
        }
    }

    static String call(ClassLoader cl, String spec, Object[] args) {
        try {
            String name = spec.split("_", 2)[1];
            Class<?> c = cl.loadClass(name + "Impl");
            Object o = c.getDeclaredConstructor().newInstance();
            Method m = Arrays.stream(c.getDeclaredMethods()).filter(x -> Modifier.isPublic(x.getModifiers())).findFirst().get();
            Object r = m.invoke(o, args);
            return String.valueOf(r);
        } catch (InvocationTargetException e) {
            return "throws " + e.getCause().getClass().getSimpleName();
        } catch (Exception e) {
            return "harness error " + e;
        }
    }
}
