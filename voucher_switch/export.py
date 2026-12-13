"""Create an aggregate-only copy for offline readers. Keep the full cell table local."""
import argparse
from pathlib import Path

from .__main__ import verify, restore
from .report import render


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("run",type=Path)
    parser.add_argument("out",type=Path)
    args = parser.parse_args()
    verify(args.run)
    rows = restore(args.run/"results.csv")
    if len(rows)!=63:
        parser.error("Expected the complete study")
    with args.out.open("x",encoding="utf8",newline="\n") as f:
        f.write(render(rows, [], "plan", public=True))


if __name__=="__main__":
    main()
