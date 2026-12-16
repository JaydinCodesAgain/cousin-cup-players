"""Audit each public commit against its explicit distribution file list."""

from pathlib import Path, PurePosixPath
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
MANIFEST = "public-files.txt"
PRIVATE_ROOTS = {".gitmodules", "compat", "cup3", "cup3_tests", "demo", "entries",
                 "official", "private", "results", "training", "data", "models"}
PRIVATE_NAMES = {".env", "my_agent.py", "referee.py", "live.py", "referee.md"}
PRIVATE_SUFFIXES = {".ckpt", ".csv", ".db", ".gguf", ".h5", ".key", ".onnx", ".parquet", ".pem",
                    ".pickle", ".pkl", ".pt", ".pth", ".safetensors", ".sqlite", ".tflite", ".zip"}


def git(*args):
    return subprocess.check_output(["git", "-C", str(ROOT), *args])


def read_allowed(text):
    paths = text.splitlines()
    if paths != sorted(set(paths)) or MANIFEST not in paths:
        raise ValueError("The distribution list must be sorted and unique and must list itself.")
    for filename in paths:
        path = PurePosixPath(filename)
        if (not path.parts or path.is_absolute() or ".." in path.parts
                or path.as_posix() != filename or "\\" in filename
                or path.parts[0].casefold() in PRIVATE_ROOTS
                or path.name.casefold() in PRIVATE_NAMES or path.name.startswith(".env.")
                or path.suffix.casefold() in PRIVATE_SUFFIXES):
            raise ValueError(f"Private or invalid distribution path: {filename!r}")
    return set(paths)


def audit():
    commits = git("rev-list", "--all", "HEAD").decode("ascii").splitlines()
    for revision in commits:
        declared = read_allowed(git("show", f"{revision}:{MANIFEST}").decode("utf-8"))
        tracked = set()
        for entry in git("ls-tree", "-r", "-z", revision).split(b"\0")[:-1]:
            header, path = entry.split(b"\t", 1)
            mode, kind, _ = header.split()
            if kind != b"blob" or mode not in (b"100644", b"100755"):
                raise ValueError(f"{revision} contains a link or submodule: {path!r}")
            tracked.add(path.decode("utf-8"))
        if tracked != declared:
            raise ValueError(f"{revision} has unlisted or missing files: {sorted(tracked ^ declared)}")
    print(f"Audited {len(commits)} public commits and their complete file lists.")


if __name__ == "__main__":
    try:
        audit()
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        sys.exit(f"Public history audit failed: {exc}")
