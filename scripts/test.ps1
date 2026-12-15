$ErrorActionPreference = "Stop"
if (Test-Path build) { Remove-Item -Recurse -Force build }
New-Item -ItemType Directory -Force build/classes | Out-Null
javac --release 17 -Xlint:all -d build/classes src/main/java/portcheck/PortCheck.java
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
javac --release 17 -Xlint:all -cp build/classes -d build/classes src/test/java/portcheck/PortCheckTest.java
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
java -ea -cp build/classes portcheck.PortCheckTest
exit $LASTEXITCODE
