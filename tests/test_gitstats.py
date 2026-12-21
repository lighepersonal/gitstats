from __future__ import annotations

import subprocess
from pathlib import Path

from gitstats import collect_stats


def test_collect_stats(tmp_path: Path) -> None:
    def g(*args: str) -> None:
        subprocess.run(["git", *args], cwd=tmp_path, check=True, capture_output=True)

    g("init", "-b", "main")
    g("config", "user.name", "Alice")
    g("config", "user.email", "alice@example.com")
    (tmp_path / "app.py").write_text("print(1)\n", encoding="utf-8")
    g("add", "app.py")
    g("commit", "-m", "init")
    (tmp_path / "app.py").write_text("print(2)\n", encoding="utf-8")
    g("add", "app.py")
    g("commit", "-m", "update")

    stats = collect_stats(tmp_path)
    assert stats.total_commits == 2
    assert stats.top_authors == (("Alice", 2),)
    assert stats.top_files == (("app.py", 2),)
    assert stats.extensions == ((".py", 1),)
