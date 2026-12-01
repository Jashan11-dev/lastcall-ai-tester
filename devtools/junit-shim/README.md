# junit-shim (development only)

A tiny stand-in for the JUnit 5 API (`@Test`, `@BeforeEach`, `Assertions`) plus a runner that
writes the same XML report format as the JUnit Platform Console Launcher.

It exists only because the environment where this harness was first developed could not
download JUnit from Maven Central. It supports just the features used by the oracle tests.

**It is never used for the experiment.** All AI-generated test suites are run with the real
JUnit 5 console launcher (`--backend junit`, the default) after `./setup.sh` downloads it.
