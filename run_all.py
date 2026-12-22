"""Запуск самотестов и демонстраций всех 6 КТ из корня репозитория."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

SOLUTIONS = [
    "kt1-fibonacci-routes/solution.py",
    "kt2-no-adjacent-ones/solution.py",
    "kt3-coin-change-tiling/solution.py",
    "kt4-king-routes/solution.py",
    "kt5-final-topic/solution.py",
    "kt6-final-subject/solution.py",
]


def main() -> int:
    root = Path(__file__).resolve().parent
    failed: list[str] = []

    for relative_path in SOLUTIONS:
        print(f"\n{'=' * 70}\n{relative_path}\n{'=' * 70}")
        result = subprocess.run([sys.executable, str(root / relative_path)], cwd=root)
        if result.returncode != 0:
            failed.append(relative_path)

    print("\n" + "=" * 70)
    if failed:
        print("ПРОВАЛЕНО:", ", ".join(failed))
        return 1
    print("Все 6 КТ: самотесты прошли успешно.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
