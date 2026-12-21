"""CLI entry point for gitstats."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from typing import Sequence

from . import collect_stats


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="gitstats",
        description="Display commit, churn, and extension analytics for a git repository.",
    )
    parser.add_argument("path", nargs="?", default=".", help="Path to git repository.")
    parser.add_argument("-n", "--top", type=int, default=10, help="Number of entries to show.")
    parser.add_argument("--json", action="store_true", help="Output report as JSON.")
    args = parser.parse_args(argv)

    try:
        stats = collect_stats(args.path, top=args.top)
    except (subprocess.CalledProcessError, FileNotFoundError) as exc:
        print(f"gitstats: {exc}", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps(stats.to_dict(), indent=2))
        return 0

    print(f"Total commits: {stats.total_commits}\n")
    print("Top authors:")
    for author, count in stats.top_authors:
        print(f"  {count:>5}  {author}")
    print("\nTop churned files:")
    for fname, count in stats.top_files:
        print(f"  {count:>5}  {fname}")
    print("\nFile extensions:")
    for ext, count in stats.extensions:
        print(f"  {count:>5}  {ext}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
