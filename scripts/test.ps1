$ErrorActionPreference = "Stop"
New-Item -ItemType Directory -Force build/test-classes | Out-Null
javac --release 17 -Xlint:all -d build/test-classes src/main/java/portcheck/PortCheck.java
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
javac --release 17 -Xlint:all -cp build/test-classes -d build/test-classes src/test/java/portcheck/PortCheckTest.java
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
java -ea -cp build/test-classes portcheck.PortCheckTest
exit $LASTEXITCODE
