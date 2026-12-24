"""Build a Windows installer and a source ZIP. Requires the project's build tools."""
from pathlib import Path
import json
import os
import shutil
import subprocess
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
CONFIG = json.loads((ROOT / "packaging/project.json").read_text(encoding="utf-8-sig"))
NAME, VERSION = CONFIG["name"], CONFIG["version"]
COMMAND = NAME.lower()


def run(*args):
    subprocess.run([str(arg) for arg in args], cwd=ROOT, check=True)


def write_launcher(payload, content):
    (payload / (COMMAND + ".cmd")).write_text(
        "@echo off\nsetlocal\n" + content + "\n", encoding="ascii"
    )


def build_payload(work, payload):
    if NAME == "ByteView":
        build = work / "build"
        run("cmake", "-S", ROOT, "-B", build, "-DCMAKE_BUILD_TYPE=Release")
        run("cmake", "--build", build, "--config", "Release")
        candidates = [build / "Release/byteview.exe", build / "byteview.exe"]
        shutil.copy2(next(p for p in candidates if p.is_file()), payload / "byteview.exe")
    elif NAME == "LogLens":
        shutil.copytree(ROOT / "src/loglens", payload / "lib/loglens",
                        ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        write_launcher(payload, 'set "PYTHONPATH=%~dp0lib"\nwhere py >nul 2>nul\nif errorlevel 1 (\n  python -m loglens %*\n) else (\n  py -3 -m loglens %*\n)')
    elif NAME == "JSONBench":
        shutil.copytree(ROOT / "src", payload / "lib")
        write_launcher(payload, 'node "%~dp0lib\\cli.js" %*')
    elif NAME == "PortCheck":
        classes = work / "classes"
        classes.mkdir()
        run("javac", "--release", "17", "-d", classes, ROOT / "src/main/java/portcheck/PortCheck.java")
        run("jar", "--create", "--file", payload / "portcheck.jar", "--main-class",
            "portcheck.PortCheck", "-C", classes, ".")
        write_launcher(payload, 'java -jar "%~dp0portcheck.jar" %*')
    else:
        raise ValueError("Unknown project: " + NAME)


def add_sources(archive, prefix):
    top_files = [".editorconfig", ".gitignore", "README.md", "CHANGELOG.md", "LICENSE",
                 "CMakeLists.txt", "pyproject.toml", "package.json"]
    folders = [".github", "src", "tests", "examples", "scripts", "packaging"]
    files = [ROOT / name for name in top_files if (ROOT / name).is_file()]
    for name in folders:
        folder = ROOT / name
        if folder.is_dir():
            files.extend(p for p in folder.rglob("*") if p.is_file()
                         and not any(part == "__pycache__" or part.endswith(".egg-info")
                                     for part in p.relative_to(ROOT).parts)
                         and p.suffix != ".pyc")
    for path in sorted(files):
        archive.write(path, prefix + path.relative_to(ROOT).as_posix())


def main():
    if os.name != "nt":
        raise SystemExit("The installer builder requires Windows and .NET Framework 4.x.")
    compiler = Path(os.environ["WINDIR"]) / "Microsoft.NET/Framework64/v4.0.30319/csc.exe"
    if not compiler.is_file():
        compiler = Path(os.environ["WINDIR"]) / "Microsoft.NET/Framework/v4.0.30319/csc.exe"
    if not compiler.is_file():
        raise SystemExit("The .NET Framework C# compiler was not found.")
    dist = ROOT / "dist"
    dist.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="package-" + COMMAND + "-") as temp:
        work = Path(temp)
        payload = work / "payload"
        payload.mkdir()
        build_payload(work, payload)
        payload_zip = work / "payload.zip"
        with zipfile.ZipFile(payload_zip, "w", zipfile.ZIP_DEFLATED) as archive:
            for path in sorted(payload.rglob("*")):
                if path.is_file():
                    archive.write(path, path.relative_to(payload).as_posix())
        name_file = work / "name.txt"
        name_file.write_text(NAME, encoding="utf-8")
        installer = work / (NAME + "-Setup.exe")
        run(compiler, "/nologo", "/optimize+", "/target:exe", "/out:" + str(installer),
            "/reference:System.IO.Compression.dll", "/reference:System.IO.Compression.FileSystem.dll",
            "/resource:" + str(payload_zip) + ",payload", "/resource:" + str(name_file) + ",appname",
            ROOT / "packaging/Installer.cs")
        output = dist / (NAME + "-" + VERSION + ".zip")
        with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as archive:
            base = NAME + "-" + VERSION + "/"
            archive.write(installer, base + installer.name)
            add_sources(archive, base + "source/")
        print(output)


if __name__ == "__main__":
    main()
