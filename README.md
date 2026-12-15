# PortCheck

A tiny Java command-line tool that tests whether one TCP endpoint accepts a connection.

PortCheck is deliberately a **single-endpoint connectivity check**, not a port scanner. It makes one connection attempt to the host and port supplied by the user.

## Requirements

- JDK 17 or newer

## Compile

Linux / macOS / Git Bash:

```bash
mkdir -p build/classes
javac --release 17 -d build/classes src/main/java/portcheck/PortCheck.java
```

Windows PowerShell:

```powershell
New-Item -ItemType Directory -Force build/classes | Out-Null
javac --release 17 -d build/classes src/main/java/portcheck/PortCheck.java
```

## Run

```bash
java -cp build/classes portcheck.PortCheck example.com 443
java -cp build/classes portcheck.PortCheck 127.0.0.1 8080 1500
```

Arguments are `HOST PORT [TIMEOUT_MS]`. The default timeout is 3000 ms. Port must be 1–65535; timeout must be 1–60000 ms.

Exit codes:

- `0`: connection succeeded.
- `1`: connection attempt failed.
- `2`: invalid arguments.

## Tests

Linux / macOS / Git Bash:

```bash
bash scripts/test.sh
```

Windows PowerShell:

```powershell
.\scripts\test.ps1
```

## License

MIT. See [LICENSE](LICENSE).
