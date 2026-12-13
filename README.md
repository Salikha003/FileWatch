# FileWatch: File Integrity Monitor (Week 1)

A Python tool that calculates SHA-256 hashes for files, stores them in a JSON
file, and shows how a one-character change produces a completely different hash.

## Legal and Ethical Note

Scanning or attacking systems you do not own or have written permission to test
is illegal. This tool only monitors my own `test_folder`. Use it only on systems
and folders you own or have explicit written permission to monitor.

## What is a cryptographic hash?

A hash function turns any input into a fixed-length "fingerprint". The same input
always gives the same hash, but changing even a single bit gives a completely
different result (the avalanche effect). This makes hashes ideal for detecting
unauthorized file changes.

## Features

- Reads files in 4096-byte chunks (low memory use, works on large files)
- Opens files in binary mode (`rb`), so any file type is supported
- Does not crash on missing folders or unreadable files
- Saves hashes to `hashes.json` and compares them later (`--save`, `--check`)
- Choose SHA-256 or SHA-1 with `-a`

## Usage

```bash
python3 setup_test_folder.py       # create test files
python3 filewatch.py               # print SHA-256 hashes
python3 filewatch.py --save        # save hashes to hashes.json
python3 filewatch.py --check       # compare with saved hashes
python3 filewatch.py -a sha1       # use SHA-1
```

## Why SHA-256 instead of SHA-1?

SHA-1 is considered broken: practical collision attacks exist (the SHAttered
attack, 2017), meaning two different files can have the same SHA-1 hash.
SHA-256 has a 256-bit output and no known practical attacks, so it is preferred
for integrity checking.

## Verification

Results were cross-checked with `sha256sum` (Linux) and
`certutil -hashfile <file> SHA256` (Windows).

