"""Read-only integrity check for the TurboExo Master 30 snapshot."""
import argparse
import hashlib
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
PREFIX = "Master assembly 30/"


def entries(name):
    result = {}
    for line in (ROOT / name).read_text(encoding="utf8").splitlines():
        digest, path = line.split("  ", 1)
        if path in result or Path(path).is_absolute() or ".." in Path(path).parts:
            raise ValueError(path)
        result[path] = digest
    return result


def check(stream, name, expected):
    h = hashlib.sha256()
    for block in iter(lambda: stream.read(2**20), b""):
        h.update(block)
    if h.hexdigest() != expected:
        raise ValueError(f"SHA-256 mismatch for {name}. Check for an LFS pointer or incomplete copy.")


def files(directory, manifest):
    records = entries(manifest)
    for path, digest in records.items():
        with (directory / path).open("rb") as stream:
            check(stream, path, digest)
    print(f"Verified {len(records)} files in {directory}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--projects", type=Path, help="Root of the archived RevoScan Projects")
    args = parser.parse_args()
    files(DATA, "data.sha256")
    members = entries("SHA256SUMS")
    with zipfile.ZipFile(DATA / "Master assembly 30.zip") as archive:
        names = [item.filename for item in archive.infolist() if not item.is_dir()]
        if sorted(names) != sorted(PREFIX + key for key in [*members, "SHA256SUMS"]):
            raise ValueError("Unexpected archive inventory")
        if archive.read(PREFIX + "SHA256SUMS") != (ROOT / "SHA256SUMS").read_bytes():
            raise ValueError("Release manifest changed")
        for path, digest in members.items():
            with archive.open(PREFIX + path) as stream:
                check(stream, path, digest)
    for name in ("Layers.json", "Register.csv"):
        with (ROOT / name).open("rb") as stream:
            check(stream, name, members[name])
    print(f"Verified {len(members)} archived files including Inspect.html and both index copies")
    if args.projects:
        files(args.projects, "projects.sha256")


if __name__ == "__main__":
    main()
