"""Smoke-test a generated Windows installer without changing the user PATH."""
from pathlib import Path
import json
import socket
import subprocess
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
config = json.loads((ROOT / "packaging/project.json").read_text(encoding="utf-8-sig"))
name, version = config["name"], config["version"]
archive_path = ROOT / "dist" / (name + "-" + version + ".zip")


def check(command, expected):
    result = subprocess.run([str(x) for x in command], capture_output=True, text=True, errors="replace")
    if result.returncode or expected not in result.stdout:
        raise RuntimeError("Command failed: " + repr(command) + "\n" + result.stdout + result.stderr)


def main():
    with tempfile.TemporaryDirectory(prefix="verify-install-") as temp:
        root = Path(temp)
        with zipfile.ZipFile(archive_path) as archive:
            names = archive.namelist()
            assert any(path.endswith("/source/README.md") for path in names)
            assert any(path.endswith("/source/packaging/Installer.cs") for path in names)
            archive.extractall(root)
        base = root / (name + "-" + version)
        target = root / "install directory"
        check([base / (name + "-Setup.exe"), "--target", target], "installed to")
        sample = root / "sample.txt"
        if name == "ByteView":
            sample.write_bytes(b"ABC")
            check([target / "byteview.exe", "--width", "2", sample], "41 42")
        elif name == "LogLens":
            sample.write_text("INFO started\nERROR failed\n", encoding="utf-8")
            check(["cmd.exe", "/d", "/c", "call", target / "loglens.cmd", sample, "--level", "ERROR", "--count"], "1")
        elif name == "JSONBench":
            sample.write_text('{"ok":true}', encoding="utf-8")
            check(["cmd.exe", "/d", "/c", "call", target / "jsonbench.cmd", "validate", sample], "Valid JSON")
        elif name == "PortCheck":
            with socket.socket() as server:
                server.bind(("127.0.0.1", 0))
                server.listen(1)
                check(["cmd.exe", "/d", "/c", "call", target / "portcheck.cmd",
                       "127.0.0.1", server.getsockname()[1], "1000"], "CONNECTED")
    print(name + " installer smoke test passed")


if __name__ == "__main__":
    main()
