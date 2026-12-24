#!/usr/bin/env sh
set -eu

mkdir -p build/test-classes
javac --release 17 -Xlint:all -d build/test-classes src/main/java/portcheck/PortCheck.java
javac --release 17 -Xlint:all -cp build/test-classes -d build/test-classes src/test/java/portcheck/PortCheckTest.java
java -ea -cp build/test-classes portcheck.PortCheckTest
