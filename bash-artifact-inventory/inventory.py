"""Read-only SHA-256 manifest generator and verifier."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def inventory(root):
    if root.is_symlink() or not root.is_dir():
        raise ValueError("root must be a real directory")
    files = {}
    def fail(error):
        raise error
    for folder, dirs, names in os.walk(root, followlinks=False, onerror=fail):
        base = Path(folder)
        for name in sorted(dirs + names):
            path = base / name
            mode = path.lstat().st_mode
            if stat.S_ISLNK(mode):
                raise ValueError(f"symbolic link not supported: {path.relative_to(root)}")
            if stat.S_ISDIR(mode):
                continue
            if not stat.S_ISREG(mode):
                raise ValueError(f"not a regular file: {path.relative_to(root)}")
            files[path.relative_to(root).as_posix()] = digest(path)
    return files


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def read_manifest(path):
    with path.open(encoding="utf-8") as stream:
        data = json.load(stream, object_pairs_hook=unique_object)
    if not isinstance(data, dict) or set(data) != {"format", "algorithm", "files"}:
        raise ValueError("invalid manifest fields")
    if type(data["format"]) is not int or data["format"] != 1 or data["algorithm"] != "sha256":
        raise ValueError("unsupported manifest format")
    files = data["files"]
    if not isinstance(files, dict):
        raise ValueError("files must be an object")
    for name, checksum in files.items():
        if not name or "\x00" in name or any(part in ("", ".", "..") for part in name.split("/")):
            raise ValueError(f"invalid relative path: {name!r}")
        if not isinstance(checksum, str) or not re.fullmatch(r"[0-9a-f]{64}", checksum):
            raise ValueError(f"invalid SHA-256 for {name!r}")
    return files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    snap = sub.add_parser("snapshot", help="print a deterministic JSON manifest")
    snap.add_argument("directory", type=Path)
    verify = sub.add_parser("verify", help="compare a directory with an existing manifest")
    verify.add_argument("directory", type=Path)
    verify.add_argument("manifest", type=Path)
    args = parser.parse_args()
    try:
        if args.command == "snapshot":
            actual = inventory(args.directory)
            print(json.dumps({"format": 1, "algorithm": "sha256", "files": actual},
                             sort_keys=True, indent=2))
            return 0
        expected = read_manifest(args.manifest)
        actual = inventory(args.directory)
        report = {
            "added": sorted(actual.keys() - expected.keys()),
            "removed": sorted(expected.keys() - actual.keys()),
            "changed": sorted(k for k in actual.keys() & expected.keys()
                              if actual[k] != expected[k]),
        }
        report["match"] = not any(report.values())
        print(json.dumps(report, sort_keys=True, indent=2))
        return 0 if report["match"] else 1
    except (OSError, ValueError) as exc:
        print(f"inventory: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
