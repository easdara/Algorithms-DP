"""КТ5. Итоговая практическая работа по теме «Динамическое программирование».

Задание: «Привести программное решение одной из 5 задач, ответить на
дополнительные вопросы преподавателя по коду».

В файле реализованы ВСЕ 5 задач, чтобы можно было выбрать любую:

  Задача 1. count_binary_strings(n) — число двоичных строк длины n без «11».
           O(n) времени, O(1) памяти.
  Задача 2. count_grid_paths(n, m) — число путей из левого верхнего угла
           поля n x m в правый нижний; ходы вправо/вниз.
           O(n * m) времени, O(m) памяти.
  Задача 3. min_path_with_diagonal(grid) — маршрут минимального веса
           с ходами вправо/вниз/по диагонали вправо-вниз; возвращает
           (минимальный вес, список клеток маршрута).
           O(n * m) времени, O(n * m) памяти (для восстановления маршрута).
  Задача 4. lis_length(nums) — длина наибольшей строго возрастающей
           подпоследовательности; O(n log n) времени, O(n) памяти.
           Есть также lis_length_dp(nums) — учебный O(n^2) вариант.
  Задача 5. longest_palindromic_subsequence(s) — длина наибольшего палиндрома,
           получаемого вычёркиванием букв; O(n^2) времени, O(n^2) памяти.
"""

from __future__ import annotations

import random
from bisect import bisect_left


# --------------------------------------------------------------------------
# Задача 1. Двоичные последовательности без двух единиц подряд
# --------------------------------------------------------------------------

def count_binary_strings(n: int) -> int:
    """K_0 = 1, K_1 = 2, K_n = K_{n-1} + K_{n-2} (n >= 2)."""
    if n < 0:
        raise ValueError("n должно быть неотрицательным числом")
    if n == 0:
        return 1
    if n == 1:
        return 2
    prev2, prev1 = 1, 2
    for _ in range(2, n + 1):
        prev2, prev1 = prev1, prev1 + prev2
    return prev1


# --------------------------------------------------------------------------
# Задача 2. Количество путей в поле n x m (вправо/вниз)
# --------------------------------------------------------------------------

def count_grid_paths(rows: int, cols: int) -> int:
    """Число путей из (0, 0) в (rows-1, cols-1), ходы вправо/вниз.

    dp[c] = dp[c] (сверху) + dp[c-1] (слева). Время O(rows*cols),
    дополнительная память O(cols). Для поля 1 x 1 ответ 1.
    """
    if rows <= 0 or cols <= 0:
        raise ValueError("размеры поля должны быть положительными")
    dp = [1] * cols  # первая строка: во все клетки один путь — только вправо
    for _ in range(1, rows):
        for c in range(1, cols):
            dp[c] += dp[c - 1]
    return dp[-1]


# --------------------------------------------------------------------------
# Задача 3. Маршрут минимального веса (вправо/вниз/по диагонали)
# --------------------------------------------------------------------------

def min_path_with_diagonal(grid: list[list[int]]) -> tuple[int, list[tuple[int, int]]]:
    """Минимальный вес маршрута из (0, 0) в (rows-1, cols-1).

    Вес маршрута — сумма чисел во всех посещённых клетках, включая старт
    и финиш. Ходы: вправо (r, c+1), вниз (r+1, c), по диагонали (r+1, c+1).

    Возвращает (минимальный_вес, маршрут) — маршрут это список координат
    клеток от старта до финиша.
    Время O(rows * cols), память O(rows * cols).
    """
    if not grid or not grid[0]:
        raise ValueError("поле не должно быть пустым")
    rows = len(grid)
    cols = len(grid[0])
    if any(len(row) != cols for row in grid):
        raise ValueError("поле должно быть прямоугольным")

    inf = float("inf")
    dp = [[inf] * cols for _ in range(rows)]
    parent: list[list[tuple[int, int] | None]] = [[None] * cols for _ in range(rows)]
    dp[0][0] = grid[0][0]

    for r in range(rows):
        for c in range(cols):
            if r == 0 and c == 0:
                continue
            best = inf
            best_prev: tuple[int, int] | None = None
            if r > 0 and dp[r - 1][c] < best:
                best = dp[r - 1][c]
                best_prev = (r - 1, c)
            if c > 0 and dp[r][c - 1] < best:
                best = dp[r][c - 1]
                best_prev = (r, c - 1)
            if r > 0 and c > 0 and dp[r - 1][c - 1] < best:
                best = dp[r - 1][c - 1]
                best_prev = (r - 1, c - 1)
            dp[r][c] = best + grid[r][c]
            parent[r][c] = best_prev

    route: list[tuple[int, int]] = []
    r, c = rows - 1, cols - 1
    while True:
        route.append((r, c))
        if r == 0 and c == 0:
            break
        previous = parent[r][c]
        assert previous is not None
        r, c = previous
    route.reverse()
    return int(dp[rows - 1][cols - 1]), route


def min_path_cost(grid: list[list[int]]) -> int:
    """Только минимальный вес маршрута (без восстановления пути)."""
    cost, _ = min_path_with_diagonal(grid)
    return cost


# --------------------------------------------------------------------------
# Задача 4. Наибольшая строго возрастающая подпоследовательность (LIS)
# --------------------------------------------------------------------------

def lis_length(nums: list[int]) -> int:
    """Длина наибольшей строго возрастающей подпоследовательности.

    Алгоритм «терпеливая сортировка» / patience sorting:
    tails[k] — минимально возможный последний элемент возрастающей
    подпоследовательности длины k+1. Для каждого x ищем первое место,
    где tails[i] >= x (bisect_left), и заменяем tails[i] на x.
    Длина tails в конце — ответ.
    Время O(n log n), память O(n).
    """
    tails: list[int] = []
    for value in nums:
        index = bisect_left(tails, value)
        if index == len(tails):
            tails.append(value)
        else:
            tails[index] = value
    return len(tails)


def lis_length_dp(nums: list[int]) -> int:
    """Учебный O(n^2) вариант: dp[i] — длина LIS, заканчивающейся в i.

    Время O(n^2), память O(n).
    """
    n = len(nums)
    if n == 0:
        return 0
    dp = [1] * n
    for i in range(n):
        for j in range(i):
            if nums[j] < nums[i] and dp[j] + 1 > dp[i]:
                dp[i] = dp[j] + 1
    return max(dp)


# --------------------------------------------------------------------------
# Задача 5. Наибольшая палиндромная подпоследовательность (LPS)
# --------------------------------------------------------------------------

def longest_palindromic_subsequence(s: str) -> int:
    """Длина наибольшего палиндрома, получаемого вычёркиванием букв.

    dp[i][j] — длина LPS в подстроке s[i..j]:
        dp[i][i] = 1;
        если s[i] == s[j]: dp[i][j] = dp[i+1][j-1] + 2
                            (при j = i + 1 внутренний интервал пуст, +2);
        иначе: dp[i][j] = max(dp[i+1][j], dp[i][j-1]).
    Время O(n^2), память O(n^2); память можно сжать до O(n) по строкам.
    """
    n = len(s)
    if n == 0:
        return 0
    dp = [[0] * n for _ in range(n)]
    for i in range(n):
        dp[i][i] = 1

    for length in range(2, n + 1):
        for i in range(n - length + 1):
            j = i + length - 1
            if s[i] == s[j]:
                dp[i][j] = (dp[i + 1][j - 1] if length > 2 else 0) + 2
            else:
                dp[i][j] = max(dp[i + 1][j], dp[i][j - 1])

    return dp[0][n - 1]


# --------------------------------------------------------------------------
# Эталонные решения для самотестов
# --------------------------------------------------------------------------

def _brute_enumerate_binary(n: int) -> int:
    from itertools import product

    return sum(1 for bits in product("01", repeat=n) if "11" not in "".join(bits))


def _brute_min_path(grid: list[list[int]]) -> int:
    rows, cols = len(grid), len(grid[0])
    best = float("inf")

    def dfs(r: int, c: int, total: int) -> None:
        nonlocal best
        total += grid[r][c]
        if r == rows - 1 and c == cols - 1:
            best = min(best, total)
            return
        for dr, dc in ((1, 0), (0, 1), (1, 1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols:
                dfs(nr, nc, total)

    dfs(0, 0, 0)
    return int(best)


def _brute_lis(nums: list[int]) -> int:
    from itertools import combinations

    n = len(nums)
    best = 0
    for mask in range(1 << n):
        chosen = [nums[i] for i in range(n) if mask & (1 << i)]
        if all(chosen[i] < chosen[i + 1] for i in range(len(chosen) - 1)):
            best = max(best, len(chosen))
    return best


def _brute_lps(s: str) -> int:
    n = len(s)
    best = 0
    for mask in range(1 << n):
        chosen = "".join(s[i] for i in range(n) if mask & (1 << i))
        if len(chosen) > best and chosen == chosen[::-1]:
            best = len(chosen)
    return best


# --------------------------------------------------------------------------
# Самопроверка и демонстрация
# --------------------------------------------------------------------------

def _self_test() -> None:
    # --- Задача 1 ---
    expected = [1, 2, 3, 5, 8, 13, 21, 34, 55, 89, 144]
    for n, value in enumerate(expected):
        assert count_binary_strings(n) == value, n
    for n in range(12):
        assert count_binary_strings(n) == _brute_enumerate_binary(n), n
    for n in range(2, 50):
        assert count_binary_strings(n) == (
            count_binary_strings(n - 1) + count_binary_strings(n - 2)
        ), n
    try:
        count_binary_strings(-1)
    except ValueError:
        pass
    else:
        raise AssertionError("отрицательное n должно бросать ValueError")

    # --- Задача 2 ---
    assert count_grid_paths(1, 1) == 1
    assert count_grid_paths(1, 5) == 1
    assert count_grid_paths(5, 1) == 1
    assert count_grid_paths(2, 2) == 2
    assert count_grid_paths(3, 3) == 6
    assert count_grid_paths(8, 8) == 3432
    import math

    for rows in range(1, 10):
        for cols in range(1, 10):
            assert count_grid_paths(rows, cols) == math.comb(rows + cols - 2, rows - 1)
    for bad in ((0, 3), (3, 0), (-1, 2)):
        try:
            count_grid_paths(*bad)
        except ValueError:
            pass
        else:
            raise AssertionError(f"некорректные размеры {bad}")

    # --- Задача 3 ---
    grid = [
        [1, 3, 1],
        [1, 5, 1],
        [4, 2, 1],
    ]
    cost, route = min_path_with_diagonal(grid)
    assert cost == 5, cost
    assert route == [(0, 0), (1, 0), (2, 1), (2, 2)], route
    assert sum(grid[r][c] for r, c in route) == cost
    assert route[0] == (0, 0) and route[-1] == (len(grid) - 1, len(grid[0]) - 1)
    for (r1, c1), (r2, c2) in zip(route, route[1:]):
        assert (r2 - r1, c2 - c1) in {(1, 0), (0, 1), (1, 1)}

    assert min_path_with_diagonal([[7]]) == (7, [(0, 0)])
    assert min_path_with_diagonal([[1, 2, 3]]) == (6, [(0, 0), (0, 1), (0, 2)])
    assert min_path_with_diagonal([[1], [2], [3]]) == (6, [(0, 0), (1, 0), (2, 0)])
    assert min_path_cost([[1, 2], [3, 4]]) == 5  # 1 -> диагональ -> 4 (1 + 4 = 5)

    rng = random.Random(42)
    for _ in range(150):
        rows = rng.randint(1, 4)
        cols = rng.randint(1, 4)
        random_grid = [[rng.randint(1, 9) for _ in range(cols)] for _ in range(rows)]
        got_cost, got_route = min_path_with_diagonal(random_grid)
        assert got_cost == _brute_min_path(random_grid), random_grid
        assert sum(random_grid[r][c] for r, c in got_route) == got_cost
        assert got_route[0] == (0, 0) and got_route[-1] == (rows - 1, cols - 1)
        for (r1, c1), (r2, c2) in zip(got_route, got_route[1:]):
            assert (r2 - r1, c2 - c1) in {(1, 0), (0, 1), (1, 1)}

    for bad_grid in ([], [[]], [[1, 2], [3]]):
        try:
            min_path_with_diagonal(bad_grid)
        except ValueError:
            pass
        else:
            raise AssertionError(f"некорректное поле {bad_grid}")

    # --- Задача 4 ---
    assert lis_length([]) == 0
    assert lis_length([5]) == 1
    assert lis_length([2, 2, 2]) == 1          # строго возрастающая
    assert lis_length([5, 4, 3, 2, 1]) == 1
    assert lis_length([1, 2, 3, 4, 5]) == 5
    assert lis_length([10, 9, 2, 5, 3, 7, 101, 18]) == 4
    assert lis_length([0, 1, 0, 3, 2, 3]) == 4
    assert lis_length([7, 7, 7, 8, 8, 9]) == 3
    assert lis_length_dp([10, 9, 2, 5, 3, 7, 101, 18]) == 4
    for _ in range(120):
        length = rng.randint(0, 10)
        values = [rng.randint(-5, 8) for _ in range(length)]
        expected = _brute_lis(values)
        assert lis_length(values) == expected, values
        assert lis_length_dp(values) == expected, values

    # --- Задача 5 ---
    assert longest_palindromic_subsequence("") == 0
    assert longest_palindromic_subsequence("A") == 1
    assert longest_palindromic_subsequence("BBABCBCAB") == 7
    assert longest_palindromic_subsequence("bbbab") == 4
    assert longest_palindromic_subsequence("cbbd") == 2
    assert longest_palindromic_subsequence("ABCDE") == 1
    assert longest_palindromic_subsequence("RACECAR") == 7
    assert longest_palindromic_subsequence("ABACDFGDCABA") == _brute_lps("ABACDFGDCABA")
    for _ in range(100):
        length = rng.randint(0, 11)
        text = "".join(rng.choice("ABC") for _ in range(length))
        assert longest_palindromic_subsequence(text) == _brute_lps(text), text

    print("KT5 self-tests: ok")


def _demo() -> None:
    print("\n--- КТ5. Задача 1: двоичные строки без «11» ---")
    for n in range(8):
        print(f"  n={n}: {count_binary_strings(n)}")

    print("\n--- КТ5. Задача 2: пути в поле 3x3 (вправо/вниз) ---")
    print("  count_grid_paths(3, 3) =", count_grid_paths(3, 3))

    print("\n--- КТ5. Задача 3: минимальный вес маршрута (3x3) ---")
    grid = [
        [1, 3, 1],
        [1, 5, 1],
        [4, 2, 1],
    ]
    for row in grid:
        print("  " + " ".join(str(x) for x in row))
    cost, route = min_path_with_diagonal(grid)
    print("  минимальный вес:", cost)
    print("  маршрут (r, c):", route)

    print("\n--- КТ5. Задача 4: наибольшая возрастающая подпоследовательность ---")
    nums = [10, 9, 2, 5, 3, 7, 101, 18]
    print("  массив:", nums)
    print("  длина LIS (O(n log n)):", lis_length(nums))
    print("  длина LIS (O(n^2)):", lis_length_dp(nums))

    print("\n--- КТ5. Задача 5: палиндромная подпоследовательность ---")
    for text in ("BBABCBCAB", "RACECAR", "ABCDE"):
        print(f"  {text!r}: {longest_palindromic_subsequence(text)}")


if __name__ == "__main__":
    _self_test()
    _demo()
