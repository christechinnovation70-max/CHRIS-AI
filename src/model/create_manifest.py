"""Print a local SHA-256 inventory in sha256sum-compatible text format.

Run only on a trusted acquisition host; independently authenticate upstream
metadata and transfer the output via a separate trusted channel.
"""
import argparse
from pathlib import Path
from local_checkpoint import _snapshot_files, sha256


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", type=Path)
    args = parser.parse_args()
    files = _snapshot_files(args.snapshot)
    if not files:
        parser.error("snapshot is empty")
    for name, path in files.items():
        print(f"{sha256(path)}  {name}")


if __name__ == "__main__":
    main()
