#!/usr/bin/env bash
# One-time setup: downloads the JUnit 5 console launcher (real JUnit, used for the experiment).
set -euo pipefail
cd "$(dirname "$0")"
JUNIT_VERSION="1.11.4"
mkdir -p lib
JAR="lib/junit-platform-console-standalone.jar"
if [ ! -f "$JAR" ]; then
  echo "Downloading JUnit Platform Console Standalone ${JUNIT_VERSION}..."
  curl -fsSL -o "$JAR" \
    "https://repo1.maven.org/maven2/org/junit/platform/junit-platform-console-standalone/${JUNIT_VERSION}/junit-platform-console-standalone-${JUNIT_VERSION}.jar"
fi
echo "Java:   $(java -version 2>&1 | head -1)"
echo "Python: $(python3 --version)"
echo "JUnit:  $JAR"
echo "Setup complete."
