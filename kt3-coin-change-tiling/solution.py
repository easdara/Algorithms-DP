"""КТ3. Одномерное ДП: задача о размене и задача о покрытии (замощении).

Задание: «Реализовать задачу в виде кода, одну из двух на выбор».
В файле реализованы обе задачи:

1. Задача о размене монетами / банкнотами:
   min_coins(coins, amount), coin_change(coins, amount)
   — минимальное число банкнот и восстановление набора номиналов.
   Время O(N * k), память O(N), где N — сумма, k — число номиналов.

2. Задача о покрытии:
   count_tilings(rows, cols) — число замощений прямоугольника плитками
   1x2 и 1x3 (с поворотами). Для прямоугольника 5x6 ответ — в демо-выводе.
   Профильное ДП по столбцам: состояние — маска занятых клеток текущего
   и следующего столбцов. Время O(cols * 2^(2*rows) * rows) для выбранной
   высоты rows, память O(2^(2*rows)) (для 5x6 это очень мало).
"""

from __future__ import annotations

import random
from collections import defaultdict


# --------------------------------------------------------------------------
# 1. Задача о размене банкнотами
# --------------------------------------------------------------------------

def _normalize_coins(coins: list[int]) -> list[int]:
    """Убрать повторы и проверить, что номиналы — положительные целые."""
    if not coins:
        return []
    for coin in coins:
        if isinstance(coin, bool) or not isinstance(coin, int) or coin <= 0:
            raise ValueError("номинал должен быть положительным целым числом")
    return sorted(set(coins))


def coin_change(coins: list[int], amount: int) -> tuple[int, list[int]]:
    """Минимальное число банкнот для суммы amount и их список.

    Возвращает (k, [b1, ..., bk]); если сумму выдать нельзя — (-1, []).
    Запасы банкнот каждого номинала неограниченны.

    DP:
        dp[0] = 0
        dp[x] = min(dp[x - c] + 1) по всем c <= x, если dp[x - c] достижимо
    parent[x] хранит последний выбранный номинал для восстановления ответа.
    Время O(amount * len(coins)), память O(amount).
    """
    if not isinstance(amount, int) or isinstance(amount, bool) or amount < 0:
        raise ValueError("amount должно быть неотрицательным целым числом")
    values = _normalize_coins(coins)
    if amount == 0:
        return 0, []

    inf = amount + 1  # больше amount банкнот положительного номинала не нужно
    dp = [inf] * (amount + 1)
    parent = [-1] * (amount + 1)
    dp[0] = 0

    for total in range(1, amount + 1):
        best = inf
        best_coin = -1
        for coin in values:
            if coin > total:
                break
            if dp[total - coin] + 1 < best:
                best = dp[total - coin] + 1
                best_coin = coin
        dp[total] = best
        parent[total] = best_coin

    if dp[amount] == inf:
        return -1, []

    used: list[int] = []
    remaining = amount
    while remaining > 0:
        coin = parent[remaining]
        used.append(coin)
        remaining -= coin
    return dp[amount], used


def min_coins(coins: list[int], amount: int) -> int:
    """Только минимальное число банкнот; -1, если сумма недостижима."""
    count, _ = coin_change(coins, amount)
    return count


def _greedy_coin_change(coins: list[int], amount: int) -> list[int] | None:
    """Жадный алгоритм — для демонстрации контрпримера со слайда."""
    used: list[int] = []
    remaining = amount
    for coin in sorted(set(coins), reverse=True):
        while remaining >= coin:
            used.append(coin)
            remaining -= coin
    return used if remaining == 0 else None


# --------------------------------------------------------------------------
# 2. Задача о покрытии: замощение прямоугольника плитками 1x2 и 1x3
# --------------------------------------------------------------------------

def count_tilings(rows: int, cols: int) -> int:
    """Число замощений прямоугольника rows x cols плитками 1x2 и 1x3.

    Плитки можно поворачивать (то есть доступны размеры 1x2, 2x1, 1x3, 3x1).
    Для пустой доски (0 строк или 0 столбцов) считаем одно пустое замощение.

    Профильное ДП по столбцам:
      состояние (cur, nxt) перед столбцом c:
        cur — маска уже занятых клеток столбца c,
        nxt — маска уже занятых клеток столбца c+1 (их заняли горизонтальные
              плитки, начатые в предыдущих столбцах);
      внутри столбца рекурсивно заполняем первую свободную клетку:
        - вертикальная 1x2 или 1x3 — только внутри текущего столбца;
        - горизонтальная 1x2 — занимает клетку в cur и в nxt;
        - горизонтальная 1x3 — занимает клетки в cur, nxt и nxt2 (c+2);
      после заполнения столбца переходим к состоянию (nxt, nxt2).

    Время O(cols * 2^(2*rows) * rows * 4) (при rows <= cols; иначе
    строки и столбцы меняются местами), память O(2^(2*rows)).
    Для доски 5x6: rows=5, cols=6, 2^(2*5)=1024 состояния — считает мгновенно.
    """
    if isinstance(rows, bool) or isinstance(cols, bool) or rows < 0 or cols < 0:
        raise ValueError("размеры доски должны быть неотрицательными целыми")
    if rows == 0 or cols == 0:
        return 1
    if rows > cols:
        # Доска симметрична относительно транспонирования; выгоднее
        # держать меньшую размерность в маске профиля.
        rows, cols = cols, rows

    dp: dict[tuple[int, int], int] = {(0, 0): 1}

    for column in range(cols):
        can_horizontal_2 = column + 1 < cols
        can_horizontal_3 = column + 2 < cols
        next_dp: dict[tuple[int, int], int] = defaultdict(int)

        for (cur, nxt), ways in dp.items():
            def fill(row: int, cur_mask: int, nxt_mask: int, nxt2_mask: int) -> None:
                if row == rows:
                    # Все клетки столбца заполнены; сдвигаем профиль.
                    next_dp[(nxt_mask, nxt2_mask)] += ways
                    return

                bit = 1 << row
                if cur_mask & bit:
                    fill(row + 1, cur_mask, nxt_mask, nxt2_mask)
                    return

                # Вертикальная плитка 1x2 (2x1).
                if row + 1 < rows and not (cur_mask & (1 << (row + 1))):
                    fill(
                        row + 1,
                        cur_mask | bit | (1 << (row + 1)),
                        nxt_mask,
                        nxt2_mask,
                    )

                # Вертикальная плитка 1x3 (3x1).
                if (
                    row + 2 < rows
                    and not (cur_mask & (1 << (row + 1)))
                    and not (cur_mask & (1 << (row + 2)))
                ):
                    fill(
                        row + 1,
                        cur_mask | bit | (1 << (row + 1)) | (1 << (row + 2)),
                        nxt_mask,
                        nxt2_mask,
                    )

                # Горизонтальная плитка 1x2.
                if can_horizontal_2 and not (nxt_mask & bit):
                    fill(
                        row + 1,
                        cur_mask | bit,
                        nxt_mask | bit,
                        nxt2_mask,
                    )

                # Горизонтальная плитка 1x3.
                if (
                    can_horizontal_3
                    and not (nxt_mask & bit)
                    and not (nxt2_mask & bit)
                ):
                    fill(
                        row + 1,
                        cur_mask | bit,
                        nxt_mask | bit,
                        nxt2_mask | bit,
                    )

            fill(0, cur, nxt, 0)

        dp = dict(next_dp)

    return dp.get((0, 0), 0)


def _brute_count_tilings(rows: int, cols: int) -> int:
    """Независимый полный перебор замощений — эталон для маленьких досок."""
    if rows == 0 or cols == 0:
        return 1
    board = [[False] * cols for _ in range(rows)]

    def first_empty():
        for r in range(rows):
            for c in range(cols):
                if not board[r][c]:
                    return r, c
        return None

    def backtrack() -> int:
        cell = first_empty()
        if cell is None:
            return 1
        r, c = cell
        total = 0
        for height, width in ((1, 2), (2, 1), (1, 3), (3, 1)):
            if r + height > rows or c + width > cols:
                continue
            cells = [
                (rr, cc)
                for rr in range(r, r + height)
                for cc in range(c, c + width)
            ]
            if any(board[rr][cc] for rr, cc in cells):
                continue
            for rr, cc in cells:
                board[rr][cc] = True
            total += backtrack()
            for rr, cc in cells:
                board[rr][cc] = False
        return total

    return backtrack()


# --------------------------------------------------------------------------
# Самопроверка и демонстрация
# --------------------------------------------------------------------------

def _self_test() -> None:
    # --- Размен: пример со слайда ---
    assert coin_change([10, 60, 100], 120) == (2, [60, 60])
    assert _greedy_coin_change([10, 60, 100], 120) == [100, 10, 10]  # хуже: 3 банкноты
    assert coin_change([60, 100], 30) == (-1, [])
    assert coin_change([60, 100], 120) == (2, [60, 60])
    assert _greedy_coin_change([60, 100], 120) is None  # жадный не находит решения

    # Простые случаи
    assert coin_change([1, 2, 5], 0) == (0, [])
    assert coin_change([1, 2, 5], 11)[0] == 3
    assert coin_change([1, 2, 5], 3)[0] == 2
    assert sum(coin_change([1, 2, 5], 3)[1]) == 3
    assert coin_change([5], 3) == (-1, [])
    assert coin_change([], 0) == (0, [])
    assert coin_change([], 5) == (-1, [])
    assert coin_change([2, 2, 3], 5) == (2, [2, 3])
    assert min_coins([1, 3, 4], 6) == 2  # 3 + 3 (жадный дал бы 4 + 1 + 1)

    # Восстановленный набор действительно даёт сумму и минимальное число
    rng = random.Random(42)
    for _ in range(120):
        k = rng.randint(1, 5)
        coins = [rng.randint(1, 20) for _ in range(k)]
        amount = rng.randint(0, 80)
        count, used = coin_change(coins, amount)
        # Эталон: BFS по суммам (независимая проверка)
        inf = 10**9
        dist = [inf] * (amount + 1)
        dist[0] = 0
        for total in range(1, amount + 1):
            for coin in coins:
                if coin <= total:
                    dist[total] = min(dist[total], dist[total - coin] + 1)
        expected = -1 if dist[amount] == inf else dist[amount]
        assert count == expected, (coins, amount, count, expected)
        if count == -1:
            assert used == []
        else:
            assert len(used) == count
            assert sum(used) == amount
            assert all(coin in coins for coin in used)

    # Некорректные входы
    for bad_amount in (-1, -5):
        try:
            coin_change([1, 2], bad_amount)
        except ValueError:
            pass
        else:
            raise AssertionError("отрицательная сумма должна бросать ValueError")
    for bad_coins in ([0], [-1], [1, 0]):
        try:
            coin_change(bad_coins, 10)
        except ValueError:
            pass
        else:
            raise AssertionError(f"некорректные номиналы {bad_coins}")

    # --- Замощение: маленькие доски и сверка с полным перебором ---
    assert count_tilings(1, 1) == 0
    assert count_tilings(1, 2) == 1
    assert count_tilings(1, 3) == 1
    assert count_tilings(1, 4) == 1
    assert count_tilings(1, 5) == 2      # 2+3, 3+2
    assert count_tilings(1, 6) == 2      # 2+2+2, 3+3
    assert count_tilings(2, 2) == 2
    assert count_tilings(2, 3) == _brute_count_tilings(2, 3)
    assert count_tilings(3, 3) == _brute_count_tilings(3, 3)

    for rows in range(1, 5):
        for cols in range(1, 5):
            if rows * cols > 12:
                continue
            assert count_tilings(rows, cols) == _brute_count_tilings(rows, cols), (rows, cols)

    # Симметрия и контрольные значения для 5x6
    answer_5x6 = count_tilings(5, 6)
    assert answer_5x6 == count_tilings(6, 5)
    assert answer_5x6 > 0
    assert count_tilings(0, 0) == 1
    assert count_tilings(0, 5) == 1

    print("KT3 self-tests: ok")


def _demo() -> None:
    print("\n--- КТ3. Задача о размене ---")
    coins = [10, 60, 100]
    amount = 120
    greedy = _greedy_coin_change(coins, amount)
    print(f"  Номиналы: {coins}, сумма N = {amount}")
    print(f"  Жадный алгоритм: {greedy} ({len(greedy)} банкноты)")
    count, used = coin_change(coins, amount)
    print(f"  DP: {count} банкноты, набор: {used}")
    print(f"  coin_change([60, 100], 30) = {coin_change([60, 100], 30)}")

    print("\n--- КТ3. Задача о покрытии (плитки 1x2 и 1x3) ---")
    for rows, cols in ((2, 2), (2, 3), (3, 4), (5, 6)):
        print(f"  {rows}x{cols}: {count_tilings(rows, cols)} способов")
    print(f"  Ответ для прямоугольника 5x6: {count_tilings(5, 6)}")


if __name__ == "__main__":
    _self_test()
    _demo()
