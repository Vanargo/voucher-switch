"""Store the rank checksums in a new file before opening any comparisons."""
import argparse
import hashlib
import json
from pathlib import Path


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("rank", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    manifest = args.rank/"manifest.json"
    data = json.loads(manifest.read_text())
    scores = sha(args.rank/"scores.csv")
    if (args.rank/"INCOMPLETE").exists() or data["command"] != "rank" or scores != data["outputs"]["scores.csv"]:
        raise SystemExit("Unfinished or altered ranking")
    with args.output.open("x", encoding="utf8", newline="\n") as f:
        json.dump({"manifest":sha(manifest), "scores":scores}, f, indent=2)
        f.write("\n")


if __name__ == "__main__":
    main()
