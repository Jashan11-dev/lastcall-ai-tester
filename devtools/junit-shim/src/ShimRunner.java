import java.io.File;
import java.io.FileWriter;
import java.io.IOException;
import java.lang.reflect.InvocationTargetException;
import java.lang.reflect.Method;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;

/** Dev-only runner. Usage: java ShimRunner <reportsDir> <TestClass>... Writes TEST-junit-jupiter.xml. */
public class ShimRunner {
    public static void main(String[] args) throws Exception {
        File reports = new File(args[0]);
        reports.mkdirs();
        StringBuilder cases = new StringBuilder();
        int tests = 0, failures = 0, errors = 0;
        for (int a = 1; a < args.length; a++) {
            Class<?> cls = Class.forName(args[a]);
            List<Method> testMethods = new ArrayList<>();
            List<Method> before = new ArrayList<>();
            for (Method m : cls.getDeclaredMethods()) {
                if (m.isAnnotationPresent(Test.class)) testMethods.add(m);
                if (m.isAnnotationPresent(BeforeEach.class)) before.add(m);
            }
            testMethods.sort(Comparator.comparing(Method::getName));
            for (Method m : testMethods) {
                tests++;
                String outcome = "";
                try {
                    var ctor = cls.getDeclaredConstructor();
                    ctor.setAccessible(true);
                    Object inst = ctor.newInstance();
                    for (Method b : before) { b.setAccessible(true); b.invoke(inst); }
                    m.setAccessible(true);
                    m.invoke(inst);
                } catch (InvocationTargetException ite) {
                    Throwable t = ite.getCause();
                    if (t instanceof AssertionError) {
                        failures++;
                        outcome = "<failure message=\"" + esc(String.valueOf(t.getMessage())) + "\" type=\"" + t.getClass().getName() + "\"/>";
                    } else {
                        errors++;
                        outcome = "<error message=\"" + esc(String.valueOf(t.getMessage())) + "\" type=\"" + t.getClass().getName() + "\"/>";
                    }
                } catch (Throwable t) {
                    errors++;
                    outcome = "<error message=\"" + esc(String.valueOf(t)) + "\" type=\"" + t.getClass().getName() + "\"/>";
                }
                cases.append("  <testcase name=\"").append(m.getName()).append("()\" classname=\"")
                     .append(cls.getName()).append("\">").append(outcome).append("</testcase>\n");
            }
        }
        try (FileWriter w = new FileWriter(new File(reports, "TEST-junit-jupiter.xml"))) {
            w.write("<?xml version=\"1.0\" encoding=\"UTF-8\"?>\n<testsuite name=\"JUnit Jupiter\" tests=\"" + tests
                    + "\" failures=\"" + failures + "\" errors=\"" + errors + "\">\n" + cases + "</testsuite>\n");
        }
        System.exit(failures + errors > 0 ? 1 : 0);
    }

    private static String esc(String s) {
        return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("\"", "&quot;");
    }
}
