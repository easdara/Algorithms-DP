"""КТ4. Многомерное ДП: количество маршрутов короля на доске n x m.

Задание: «Реализовать программно решение задачи, любой из 3 на выбор».
На доске n x m король стоит в левом верхнем углу (0, 0) и должен попасть
в правый нижний (n-1, m-1). Реализованы все три варианта из материала темы:

  Вариант 1 — ходим только на одну клетку вниз или вправо;
              W(a, b) = W(a, b-1) + W(a-1, b).
  Вариант 2 — дополнительно можно ходить по диагонали вправо-вниз;
              W(a, b) = W(a, b-1) + W(a-1, b) + W(a-1, b-1).
  Вариант 3 — некоторые клетки «запретные»: король не может на них ходить;
              для запретной клетки W(a, b) = 0.

Все варианты считает одна функция count_king_paths:
  allow_diagonal=False, blocked=... — вариант 1 или 3;
  allow_diagonal=True,  blocked=... — вариант 2 (или 3 с диагональю).

DP идёт по строкам сверху вниз, внутри строки слева направо. Хранится
только одна строка dp длины m:
    top       = dp[c]        (значение из предыдущей строки, сверху)
    left      = dp[c-1]      (уже обновлённое значение слева)
    diag      = prev_diag    (старое dp[c-1] из предыдущей строки)
Время O(n * m), дополнительная память O(m) (или O(min(n, m)) при
транспонировании, если поменять местами n и m).
"""

from __future__ import annotations

import math
import random


def count_king_paths(
    rows: int,
    cols: int,
    blocked: set[tuple[int, int]] | None = None,
    allow_diagonal: bool = False,
) -> int:
    """Число маршрутов короля из (0, 0) в (rows-1, cols-1).

    rows, cols   — размеры доски (положительные целые);
    blocked      — множество запретных клеток (r, c), индексация с нуля;
    allow_diagonal — разрешён ли ход по диагонали вправо-вниз.

    Если старт или финиш запретны — возвращает 0.
    Время O(rows * cols), память O(cols).
    """
    if rows <= 0 or cols <= 0:
        raise ValueError("размеры доски должны быть положительными")
    blocked_set = set() if blocked is None else set(blocked)

    if (0, 0) in blocked_set or (rows - 1, cols - 1) in blocked_set:
        return 0

    dp = [0] * cols

    for r in range(rows):
        prev_diag = 0  # старое dp[c-1] из предыдущей строки
        for c in range(cols):
            top = dp[c]  # старое значение dp[c] до перезаписи

            if (r, c) in blocked_set:
                dp[c] = 0
            elif r == 0 and c == 0:
                dp[c] = 1
            else:
                left = dp[c - 1] if c > 0 else 0
                diag = prev_diag if allow_diagonal else 0
                dp[c] = top + left + diag

            prev_diag = top

    return dp[-1]


def count_paths_right_down(
    rows: int, cols: int, blocked: set[tuple[int, int]] | None = None
) -> int:
    """Вариант 1 (и вариант 3): только вниз/вправо, с учётом запретных клеток."""
    return count_king_paths(rows, cols, blocked=blocked, allow_diagonal=False)


def count_paths_with_diagonal(
    rows: int, cols: int, blocked: set[tuple[int, int]] | None = None
) -> int:
    """Вариант 2: вниз, вправо или по диагонали вправо-вниз."""
    return count_king_paths(rows, cols, blocked=blocked, allow_diagonal=True)


# --------------------------------------------------------------------------
# Самопроверка и демонстрация
# --------------------------------------------------------------------------

def _brute_paths(rows, cols, blocked=frozenset(), allow_diagonal=False) -> int:
    """DFS-эталон для маленьких досок."""
    blocked = set(blocked)
    if (0, 0) in blocked or (rows - 1, cols - 1) in blocked:
        return 0

    def dfs(r: int, c: int) -> int:
        if r == rows - 1 and c == cols - 1:
            return 1
        total = 0
        moves = [(1, 0), (0, 1)]
        if allow_diagonal:
            moves.append((1, 1))
        for dr, dc in moves:
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols and (nr, nc) not in blocked:
                total += dfs(nr, nc)
        return total

    return dfs(0, 0)


def _reference_2d(rows, cols, blocked, allow_diagonal) -> int:
    """Независимая двумерная версия DP для сверки."""
    blocked_set = set(blocked)
    dp = [[0] * cols for _ in range(rows)]
    for r in range(rows):
        for c in range(cols):
            if (r, c) in blocked_set:
                dp[r][c] = 0
            elif r == 0 and c == 0:
                dp[r][c] = 1
            else:
                value = 0
                if r > 0:
                    value += dp[r - 1][c]
                if c > 0:
                    value += dp[r][c - 1]
                if allow_diagonal and r > 0 and c > 0:
                    value += dp[r - 1][c - 1]
                dp[r][c] = value
    return dp[rows - 1][cols - 1]


def _self_test() -> None:
    # --- Вариант 1: совпадение с биномиальными коэффициентами C(n+m-2, n-1) ---
    for rows in range(1, 12):
        for cols in range(1, 12):
            expected = math.comb(rows + cols - 2, rows - 1)
            assert count_paths_right_down(rows, cols) == expected, (rows, cols)

    assert count_paths_right_down(8, 8) == 3432  # классическая доска 8x8
    assert count_paths_right_down(1, 1) == 1
    assert count_paths_right_down(1, 5) == 1

    # --- Вариант 2: числа Деланнуа (Delannoy numbers) ---
    # D(0, 0) = 1, D(1, 1) = 3, D(2, 2) = 13, D(7, 7) = 48639.
    expected_delannoy = {
        (1, 1): 1,
        (2, 2): 3,
        (3, 3): 13,
        (4, 4): 63,
        (5, 5): 321,
        (8, 8): 48639,
    }
    for (rows, cols), expected in expected_delannoy.items():
        assert count_paths_with_diagonal(rows, cols) == expected, (rows, cols)

    # Рекурсия Деланнуа: D(n, m) = D(n-1, m) + D(n, m-1) + D(n-1, m-1)
    for rows in range(2, 15):
        for cols in range(2, 15):
            assert count_paths_with_diagonal(rows, cols) == (
                count_paths_with_diagonal(rows - 1, cols)
                + count_paths_with_diagonal(rows, cols - 1)
                + count_paths_with_diagonal(rows - 1, cols - 1)
            ), (rows, cols)

    # --- Вариант 3: запретные клетки ---
    assert count_paths_right_down(3, 3, blocked={(1, 1)}) == 2
    assert count_paths_right_down(3, 3, blocked={(0, 0)}) == 0
    assert count_paths_right_down(3, 3, blocked={(2, 2)}) == 0
    assert count_paths_with_diagonal(3, 3, blocked={(1, 1)}) == 4
    # Полностью перекрытая строка/столбец
    assert count_paths_right_down(3, 3, blocked={(0, 1), (0, 2), (1, 2), (2, 2)}) == 0
    assert count_paths_right_down(3, 3, blocked={(1, 0), (1, 1), (1, 2)}) == 0
    # Запретная клетка вне доски просто игнорируется
    assert count_paths_right_down(3, 3, blocked={(100, 100)}) == 6

    # --- Сверка с независимой двумерной версией на случайных досках ---
    rng = random.Random(42)
    for _ in range(200):
        rows = rng.randint(1, 6)
        cols = rng.randint(1, 6)
        cells = [(r, c) for r in range(rows) for c in range(cols)]
        blocked = {cell for cell in cells if rng.random() < 0.25}
        for allow_diagonal in (False, True):
            expected = _reference_2d(rows, cols, blocked, allow_diagonal)
            got = count_king_paths(rows, cols, blocked, allow_diagonal)
            assert got == expected, (rows, cols, blocked, allow_diagonal)

    # --- Сверка с DFS-перебором на совсем маленьких досках ---
    for rows in range(1, 5):
        for cols in range(1, 5):
            cells = [(r, c) for r in range(rows) for c in range(cols)]
            blocked_sets = [frozenset()]
            if cells:
                blocked_sets.append(frozenset({cells[0]}))
                blocked_sets.append(frozenset({cells[-1]}))
                if len(cells) > 2:
                    blocked_sets.append(frozenset({cells[len(cells) // 2]}))
            for blocked in blocked_sets:
                for allow_diagonal in (False, True):
                    assert count_king_paths(rows, cols, blocked, allow_diagonal) == _brute_paths(
                        rows, cols, blocked, allow_diagonal
                    ), (rows, cols, blocked, allow_diagonal)

    # Некорректные размеры
    for rows, cols in ((0, 5), (5, 0), (-1, 5)):
        try:
            count_king_paths(rows, cols)
        except ValueError:
            pass
        else:
            raise AssertionError("неположительный размер доски должен бросать ValueError")

    print("KT4 self-tests: ok")


def _demo() -> None:
    print("\n--- КТ4. Маршруты короля на доске ---")

    print("\nВариант 1 (вниз/вправо), доска 3x3:")
    print("  количество маршрутов:", count_paths_right_down(3, 3))
    print("  доска 8x8:", count_paths_right_down(8, 8))

    print("\nВариант 2 (вниз/вправо/по диагонали), доска 3x3:")
    print("  количество маршрутов:", count_paths_with_diagonal(3, 3))
    print("  доска 8x8:", count_paths_with_diagonal(8, 8))

    blocked = {(1, 1)}
    print("\nВариант 3 (запретная клетка (1, 1), доска 3x3, ходы вниз/вправо):")
    print("  количество маршрутов:", count_paths_right_down(3, 3, blocked=blocked))
    print("  (было 6, клетка (1, 1) лежит на 4 маршрутах, осталось 2)")

    print("\nТаблица для доски 4x4 (вариант 1 / вариант 2):")
    for rows, cols in ((1, 4), (2, 4), (3, 4), (4, 4)):
        print(
            f"  {rows}x{cols}: "
            f"{count_paths_right_down(rows, cols)} / "
            f"{count_paths_with_diagonal(rows, cols)}"
        )


if __name__ == "__main__":
    _self_test()
    _demo()
