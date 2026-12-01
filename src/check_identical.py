"""check_identical.py: helper for the brief's "run twice" (docs/verification/run_twice.md). Not a pipeline step.

Compares what a re-run produced with the first run:
  - results/<folder>/  against the last commit (git), file by file
  - data/derived/      against a backup copy made before the re-run (data/derived was not yet in git then)
An .xlsx file is compared by its cell values, not its bytes (Excel files store a creation time, so two
identical tables never have identical bytes). Everything else is compared byte for byte.

Run from the project root:
  uv run python src/check_identical.py <backup_of_data_derived> [results_folder ...]
Prints one line per file: identical / DIFFERENT / new / missing.
"""

import hashlib
import io
import subprocess
import sys
from pathlib import Path

import pandas as pd


def same_xlsx(a: bytes, b: bytes) -> bool:
    sa = pd.read_excel(io.BytesIO(a), sheet_name=None)
    sb = pd.read_excel(io.BytesIO(b), sheet_name=None)
    return sa.keys() == sb.keys() and all(sa[k].equals(sb[k]) for k in sa)


def same(path: str, a: bytes, b: bytes) -> bool:
    if path.endswith(".xlsx"):
        return same_xlsx(a, b)
    return hashlib.md5(a).digest() == hashlib.md5(b).digest()


def git_bytes(path: str):
    r = subprocess.run(["git", "show", f"HEAD:{path}"], capture_output=True)
    return r.stdout if r.returncode == 0 else None


def main():
    backup = Path(sys.argv[1])
    folders = sys.argv[2:]
    n_diff = 0
    for folder in folders:  # results/ against git
        tracked = subprocess.run(["git", "ls-files", folder], capture_output=True, text=True).stdout.split()
        now = sorted(str(p) for p in Path(folder).rglob("*") if p.is_file())
        for p in sorted(set(tracked) | set(now)):
            old = git_bytes(p)
            if not Path(p).exists():
                status = "missing"
            elif old is None:
                status = "new (not in git)"
            else:
                status = "identical" if same(p, old, Path(p).read_bytes()) else "DIFFERENT"
            n_diff += status != "identical"
            print(f"{status:18} {p}")
    for p in sorted(backup.rglob("*")):  # data/derived against the backup
        if not p.is_file():
            continue
        rel = p.relative_to(backup)
        cur = Path("data/derived") / rel
        if not cur.exists():
            status = "missing"
        else:
            status = "identical" if same(str(cur), p.read_bytes(), cur.read_bytes()) else "DIFFERENT"
        n_diff += status != "identical"
        print(f"{status:18} data/derived/{rel}")
    for p in sorted(Path("data/derived").rglob("*")):
        if p.is_file() and not (backup / p.relative_to("data/derived")).exists():
            n_diff += 1
            print(f"{'new (no backup)':18} {p}")
    print(f"\n{n_diff} file(s) not identical")


if __name__ == "__main__":
    main()
