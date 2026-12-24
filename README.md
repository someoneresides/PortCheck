# PortCheck

[![Tests](https://github.com/someoneresides/PortCheck/actions/workflows/tests.yml/badge.svg)](https://github.com/someoneresides/PortCheck/actions/workflows/tests.yml)

A tiny Java command-line tool that tests whether one TCP endpoint accepts a connection.

PortCheck is deliberately a **single-endpoint connectivity check**, not a port scanner. It makes one connection attempt to the host and port supplied by the user.

## Windows installer and source ZIP

Download the ZIP from the [Packaging workflow](https://github.com/someoneresides/PortCheck/actions/workflows/package.yml) artifacts after a successful run. Extract it and run `PortCheck-Setup.exe`. The installer copies the command to your local Programs folder and adds that folder to your user PATH. Open a new terminal afterward.

The installer is unsigned. Its source and the complete project source are included in the ZIP under `source/`. The default installation is per-user and does not require administrator access.

The installed command requires Java 17 or newer.

To build the ZIP from source on Windows, run `python packaging/package.py`. This requires Python 3.10+, .NET Framework 4.x, and a JDK 17 or newer. The ZIP is written to `dist/`.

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

The connection timeout does not include DNS resolution time.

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
