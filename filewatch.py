"""
FileWatch - File Integrity Monitor (Week 1 + Week 2)

Commands:
  hash      Print hashes of all files in a folder
  baseline  Save a baseline snapshot (hashes, sizes, times) to baseline.json
  check     Compare the folder with the baseline and report changes

LEGAL NOTE: Only use this tool on folders you own or have
written permission to monitor.
"""
import argparse
import hashlib
import json
import sys
from datetime import datetime
from pathlib import Path

CHUNK_SIZE = 4096
BASELINE_FILE = "baseline.json"

ALGORITHMS = {
    "sha256": hashlib.sha256,
    "sha1": hashlib.sha1,
}


def hash_file(path, algorithm="sha256"):
    """Return the hex hash of a file, or None if it cannot be read."""
    hasher = ALGORITHMS[algorithm]()
    try:
        with open(path, "rb") as f:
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


def build_snapshot(folder, algorithm="sha256"):
    """
    Walk a folder (including subfolders) and return a dictionary:
        {relative_path: {"hash": ..., "size": ..., "mtime": ...}}
    Relative paths are used so the baseline still works if the folder moves.
    Returns None if the folder does not exist.
    """
    folder = Path(folder)
    if not folder.is_dir():
        print(f"[ERROR] Folder not found: {folder}", file=sys.stderr)
        return None

    snapshot = {}
    for path in sorted(folder.rglob("*")):
        if not path.is_file():
            continue
        digest = hash_file(path, algorithm)
        if digest is None:  # unreadable file: skip it (error already printed)
            continue
        stat = path.stat()
        rel = path.relative_to(folder).as_posix()
        snapshot[rel] = {
            "hash": digest,
            "size": stat.st_size,
            "mtime": stat.st_mtime,
        }
    return snapshot


def save_baseline(snapshot, algorithm, baseline_path=BASELINE_FILE):
    """Save a snapshot to a JSON baseline file."""
    data = {
        "algorithm": algorithm,
        "created": datetime.now().isoformat(timespec="seconds"),
        "files": snapshot,
    }
    try:
        with open(baseline_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
    except OSError as e:
        print(f"[ERROR] Could not write {baseline_path}: {e}", file=sys.stderr)
        return False
    return True


def load_baseline(baseline_path=BASELINE_FILE):
    """Load a baseline from JSON. Returns None if it is missing or invalid."""
    try:
        with open(baseline_path, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"[ERROR] {baseline_path} not found. Run 'baseline' first.",
              file=sys.stderr)
    except json.JSONDecodeError:
        print(f"[ERROR] {baseline_path} is not valid JSON.", file=sys.stderr)
    return None


def compare_snapshots(old, new):
    """Compare two snapshots using set operations on their paths."""
    old_paths, new_paths = set(old), set(new)
    added = sorted(new_paths - old_paths)
    deleted = sorted(old_paths - new_paths)
    modified = sorted(
        p for p in old_paths & new_paths if old[p]["hash"] != new[p]["hash"]
    )
    return {"added": added, "modified": modified, "deleted": deleted}


def _fmt_time(timestamp):
    return datetime.fromtimestamp(timestamp).strftime("%Y-%m-%d %H:%M:%S")


def print_report(changes, old, new):
    """Print added, modified and deleted files in separate sections."""
    print("=" * 22, "INTEGRITY REPORT", "=" * 22)

    print(f"\nADDED ({len(changes['added'])})")
    for p in changes["added"]:
        info = new[p]
        print(f"  + {p}  (size {info['size']} B, modified {_fmt_time(info['mtime'])})")
    if not changes["added"]:
        print("  (none)")

    print(f"\nMODIFIED ({len(changes['modified'])})")
    for p in changes["modified"]:
        o, n = old[p], new[p]
        print(f"  ~ {p}")
        print(f"      hash : {o['hash'][:16]}... -> {n['hash'][:16]}...")
        print(f"      size : {o['size']} B -> {n['size']} B")
        print(f"      time : {_fmt_time(o['mtime'])} -> {_fmt_time(n['mtime'])}")
    if not changes["modified"]:
        print("  (none)")

    print(f"\nDELETED ({len(changes['deleted'])})")
    for p in changes["deleted"]:
        print(f"  - {p}")
    if not changes["deleted"]:
        print("  (none)")

    total = sum(len(v) for v in changes.values())
    print("\n" + "=" * 62)
    print(f"Total changes: {total}" if total else "No changes detected.")
    return total


# ---------- command handlers ----------

def cmd_hash(args):
    snapshot = build_snapshot(args.folder, args.algorithm)
    if snapshot is None:
        return 1
    print(f"Algorithm: {args.algorithm.upper()} | Folder: {args.folder}")
    print("-" * 90)
    for path, info in snapshot.items():
        print(f"{path:<28} {info['hash']}")
    print("-" * 90)
    print(f"Total files: {len(snapshot)}")
    return 0


def cmd_baseline(args):
    snapshot = build_snapshot(args.folder, args.algorithm)
    if snapshot is None:
        return 1
    if save_baseline(snapshot, args.algorithm, args.baseline_file):
        print(f"Baseline saved: {len(snapshot)} files "
              f"({args.algorithm.upper()}) -> {args.baseline_file}")
        return 0
    return 1


def cmd_check(args):
    baseline = load_baseline(args.baseline_file)
    if baseline is None:
        return 1
    algorithm = baseline["algorithm"]
    new = build_snapshot(args.folder, algorithm)
    if new is None:
        return 1
    print(f"Algorithm: {algorithm.upper()} | Folder: {args.folder} "
          f"| Baseline: {baseline['created']}")
    changes = compare_snapshots(baseline["files"], new)
    total = print_report(changes, baseline["files"], new)
    return 1 if total else 0


def build_parser():
    parser = argparse.ArgumentParser(
        description="FileWatch - file integrity monitor"
    )
    sub = parser.add_subparsers(dest="command", required=True)

    def add_common(p, with_baseline=False):
        p.add_argument("folder", nargs="?", default="test_folder",
                       help="Folder to monitor (default: test_folder)")
        if with_baseline:
            p.add_argument("-b", "--baseline-file", default=BASELINE_FILE,
                           help=f"Baseline file (default: {BASELINE_FILE})")

    p_hash = sub.add_parser("hash", help="Print hashes of all files")
    add_common(p_hash)
    p_hash.add_argument("-a", "--algorithm", choices=ALGORITHMS.keys(),
                        default="sha256")
    p_hash.set_defaults(func=cmd_hash)

    p_base = sub.add_parser("baseline", help="Save a baseline snapshot")
    add_common(p_base, with_baseline=True)
    p_base.add_argument("-a", "--algorithm", choices=ALGORITHMS.keys(),
                        default="sha256")
    p_base.set_defaults(func=cmd_baseline)

    p_check = sub.add_parser("check", help="Compare folder with the baseline")
    add_common(p_check, with_baseline=True)
    p_check.set_defaults(func=cmd_check)

    return parser


def main():
    args = build_parser().parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
