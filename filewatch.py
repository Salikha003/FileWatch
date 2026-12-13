"""
FileWatch - Week 1: File hashing with a JSON hash database.

LEGAL NOTE: Only use this tool on folders you own or have
written permission to monitor.
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

CHUNK_SIZE = 4096          # read files in 4 KB chunks to keep memory low
HASH_DB = "hashes.json"    # where saved hashes are stored

ALGORITHMS = {
    "sha256": hashlib.sha256,
    "sha1": hashlib.sha1,
}


def hash_file(path, algorithm="sha256"):
    """Return the hex hash of a file, or None if it cannot be read."""
    hasher = ALGORITHMS[algorithm]()
    try:
        with open(path, "rb") as f:  # binary mode works for any file type
            while chunk := f.read(CHUNK_SIZE):
                hasher.update(chunk)
    except FileNotFoundError:
        print(f"[ERROR] File not found: {path}", file=sys.stderr)
        return None
    except PermissionError:
        print(f"[ERROR] Permission denied: {path}", file=sys.stderr)
        return None
    except OSError as e:
        print(f"[ERROR] Could not read {path}: {e}", file=sys.stderr)
        return None
    return hasher.hexdigest()


def hash_folder(folder, algorithm="sha256"):
    """Return a {filename: hash} dictionary for all files in a folder."""
    folder = Path(folder)
    if not folder.is_dir():
        print(f"[ERROR] Folder not found: {folder}", file=sys.stderr)
        return {}

    results = {}
    for path in sorted(folder.iterdir()):
        if path.is_file():
            results[path.name] = hash_file(path, algorithm)
    return results


def save_hashes(hashes, folder, algorithm, db_path=HASH_DB):
    """Save hashes to a JSON file."""
    data = {"algorithm": algorithm, "folder": str(folder), "hashes": hashes}
    try:
        with open(db_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
    except OSError as e:
        print(f"[ERROR] Could not write {db_path}: {e}", file=sys.stderr)
        return False
    return True


def load_hashes(db_path=HASH_DB):
    """Load saved hashes from JSON. Return None if unavailable."""
    try:
        with open(db_path, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"[ERROR] {db_path} not found. Run with --save first.", file=sys.stderr)
    except json.JSONDecodeError:
        print(f"[ERROR] {db_path} is not valid JSON.", file=sys.stderr)
    return None


def print_hashes(results):
    for name, digest in results.items():
        print(f"{name:<18} {digest if digest else 'UNREADABLE'}")


def check_integrity(saved, current):
    """Compare saved hashes with current ones. Return number of changes."""
    changes = 0
    print("=" * 20, "INTEGRITY REPORT", "=" * 20)
    for name in sorted(set(saved) | set(current)):
        if name not in saved:
            status = "NEW"
        elif name not in current:
            status = "DELETED"
        elif current[name] is None:
            status = "UNREADABLE"
        elif saved[name] != current[name]:
            status = "MODIFIED"
        else:
            status = "UNCHANGED"

        if status != "UNCHANGED":
            changes += 1
        print(f"[{status}]".ljust(13), name)
        if status == "MODIFIED":
            print(f"    old: {saved[name]}")
            print(f"    new: {current[name]}")
    print("=" * 58)
    print(f"Changes found: {changes}")
    return changes


def main():
    parser = argparse.ArgumentParser(
        description="FileWatch - file hashing for integrity checking"
    )
    parser.add_argument("folder", nargs="?", default="test_folder",
                        help="Folder to hash (default: test_folder)")
    parser.add_argument("-a", "--algorithm", choices=ALGORITHMS.keys(),
                        default="sha256", help="Hash algorithm (default: sha256)")
    parser.add_argument("--save", action="store_true",
                        help=f"Save current hashes to {HASH_DB}")
    parser.add_argument("--check", action="store_true",
                        help=f"Compare current hashes with {HASH_DB}")
    args = parser.parse_args()

    print(f"Algorithm: {args.algorithm.upper()} | Folder: {args.folder}")
    print("-" * 90)

    if args.check:
        saved = load_hashes()
        if saved is None:
            return 1
        if saved["algorithm"] != args.algorithm:
            print(f"[ERROR] Saved hashes use {saved['algorithm']}; "
                  f"run with -a {saved['algorithm']}.", file=sys.stderr)
            return 1
        current = hash_folder(args.folder, args.algorithm)
        return 1 if check_integrity(saved["hashes"], current) else 0

    results = hash_folder(args.folder, args.algorithm)
    print_hashes(results)
    print("-" * 90)
    print(f"Total files: {len(results)}")

    if args.save and results:
        if save_hashes(results, args.folder, args.algorithm):
            print(f"Hashes saved to {HASH_DB}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
