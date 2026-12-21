"""Zero-dependency git repository analytics."""

from __future__ import annotations

import subprocess
from collections import Counter
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class RepoStats:
    total_commits: int
    top_authors: tuple[tuple[str, int], ...]
    top_files: tuple[tuple[str, int], ...]
    extensions: tuple[tuple[str, int], ...]

    def to_dict(self) -> dict[str, object]:
        return {
            "total_commits": self.total_commits,
            "top_authors": [{"author": a, "commits": c} for a, c in self.top_authors],
            "top_files": [{"file": f, "touches": n} for f, n in self.top_files],
            "extensions": [{"ext": e, "files": n} for e, n in self.extensions],
        }


def _git(args: list[str], cwd: Path) -> str:
    proc = subprocess.run(
        ["git", *args],
        cwd=cwd,
        text=True,
        capture_output=True,
        check=True,
    )
    return proc.stdout


def collect_stats(path: str | Path = ".", *, top: int = 10) -> RepoStats:
    repo = Path(path)
    authors_out = _git(["log", "--format=%an"], repo)
    author_counts = Counter(line.strip() for line in authors_out.splitlines() if line.strip())

    files_out = _git(["log", "--name-only", "--format="], repo)
    file_counts = Counter(line.strip() for line in files_out.splitlines() if line.strip())

    tracked_out = _git(["ls-files"], repo)
    ext_counts: Counter[str] = Counter()
    for line in tracked_out.splitlines():
        p = Path(line.strip())
        if not line.strip():
            continue
        ext_counts[p.suffix.lower() or "<no-ext>"] += 1

    return RepoStats(
        total_commits=sum(author_counts.values()),
        top_authors=tuple(author_counts.most_common(top)),
        top_files=tuple(file_counts.most_common(top)),
        extensions=tuple(ext_counts.most_common(top)),
    )


__all__ = ["RepoStats", "collect_stats"]
