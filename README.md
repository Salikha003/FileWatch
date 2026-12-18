# FileWatch: File Integrity Monitor

A Python file integrity monitor. It saves a baseline of file hashes and later
reports which files were **added**, **modified** or **deleted**.

## Legal and Ethical Note

Scanning or attacking systems you do not own or have written permission to test
is illegal. This tool only monitors my own `test_folder`. Use it only on systems
and folders you own or have explicit written permission to monitor.

## Features

- SHA-256 hashing in 4096-byte chunks, binary mode (`rb`)
- Walks folders including subfolders
- Baseline saved to `baseline.json` using relative paths (works if the folder moves)
- Separate reports for added, modified and deleted files
- Records file size and modified time and shows them in the change report
- Safe error handling for missing folders and unreadable files
- SHA-256 or SHA-1 (`-a`); SHA-256 is preferred because SHA-1 has practical
  collision attacks (SHAttered, 2017)
- Automated tests with `pytest`

## Usage

```bash
python3 setup_test_folder.py        # create test files
python3 filewatch.py hash           # print hashes
python3 filewatch.py baseline       # save baseline.json
python3 filewatch.py check          # compare folder with the baseline
python3 -m pytest -v                # run tests
```

`check` exits with code 1 if changes are found and 0 if the folder is unchanged.

## How it works

1. `build_snapshot()` walks the folder and builds `{relative_path: hash, size, mtime}`.
2. `baseline` saves that snapshot as JSON.
3. `check` builds a new snapshot and compares the two using set operations on the paths:
   - added = new paths - old paths
   - deleted = old paths - new paths
   - modified = paths in both whose hash differs

## Demo

![Baseline](screenshots/w2_1_baseline.png)
![Changes detected](screenshots/w2_4_changes.png)
![Tests](screenshots/w2_6_pytest.png)

## Roadmap

- Week 3: Continuous monitoring and alerts
- Week 4: Integrity report and dashboard
