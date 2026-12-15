#!/usr/bin/env sh
set -eu

rm -rf build
mkdir -p build/classes
javac --release 17 -Xlint:all -d build/classes src/main/java/portcheck/PortCheck.java
javac --release 17 -Xlint:all -cp build/classes -d build/classes src/test/java/portcheck/PortCheckTest.java
java -ea -cp build/classes portcheck.PortCheckTest
