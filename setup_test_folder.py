"""
setup_test_folder.py
Creates a test_folder with small text files for FileWatch to hash.
"""
from pathlib import Path

FOLDER = Path("test_folder")
FOLDER.mkdir(exist_ok=True)

files = {
    "notes.txt": "Today I am learning cybersecurity.",
    "todo.txt": "1. Hashing\n2. Baseline\n3. Monitoring\n4. Report",
    "readme_test.txt": "This is a test file for integrity checking.",
    "config.txt": "debug=false\nport=8080\nhost=localhost",
    "log.txt": "Server started successfully.",
    "poem.txt": "Hello world!",
    "data.txt": "user=admin\nrole=tester",
}

for name, content in files.items():
    (FOLDER / name).write_text(content, encoding="utf-8")

print(f"Created {len(files)} test files in '{FOLDER}'.")
