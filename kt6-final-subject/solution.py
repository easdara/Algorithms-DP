"""КТ6. Итоговая практическая работа по предмету (5 задач / вариантов).

Задание: «Реализовать код для решения задачи (по вариантам)».
На странице темы приведены 5 условий. В файле реализованы ВСЕ 5 задач,
чтобы можно было сдать нужный вариант и ответить на вопросы по любому:

  1. max_area_of_island(grid) — максимальная площадь острова в бинарной
     матрице (остров — 4-связная группа единиц). Обход в глубину/ширину.
     Время O(m * n), память O(m * n).

  2. rotting_oranges(grid) — минимальное время, за которое портятся все
     свежие апельсины (0 — пусто, 1 — свежий, 2 — испорченный), или -1.
     Многоисточниковый BFS по слоям.
     Время O(m * n), память O(m * n).

  3. climb_stairs(n) — число способов подняться на n ступеней шагами
     +1 или +2. Это числа Фибоначчи; итеративное ДП.
     Время O(n), память O(1).

  4. count_palindromic_substrings(s) — количество палиндромных подстрок
     (подстроки идут подряд, считаются с учётом позиций).
     Расширение вокруг каждого центра (2n-1 центров).
     Время O(n^2), память O(1) дополнительно.

  5. max_coins(nums) — максимальное число монет при взрыве всех шариков.
     Интервальное ДП: последним взрываем шарик k в интервале (i, j).
     Время O(n^3), память O(n^2).

Функции не изменяют переданные матрицы (работают с копиями).
"""

from __future__ import annotations

import random
from collections import deque
from functools import lru_cache


# --------------------------------------------------------------------------
# Задача 1. Максимальная площадь острова
# --------------------------------------------------------------------------

def max_area_of_island(grid: list[list[int]]) -> int:
    """Максимальная площадь 4-связного острова из единиц (0, если островов нет)."""
    if not grid or not grid[0]:
        return 0
    rows, cols = len(grid), len(grid[0])
    if any(len(row) != cols for row in grid):
        raise ValueError("матрица должна быть прямоугольной")

    visited = [row[:] for row in grid]  # копия, чтобы не портить входные данные
    best = 0
    directions = ((1, 0), (-1, 0), (0, 1), (0, -1))

    for start_r in range(rows):
        for start_c in range(cols):
            if visited[start_r][start_c] != 1:
                continue
            visited[start_r][start_c] = 0
            stack = [(start_r, start_c)]
            area = 0
            while stack:
                r, c = stack.pop()
                area += 1
                for dr, dc in directions:
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < rows and 0 <= nc < cols and visited[nr][nc] == 1:
                        visited[nr][nc] = 0
                        stack.append((nr, nc))
            if area > best:
                best = area
    return best


# --------------------------------------------------------------------------
# Задача 2. Гниющие апельсины
# --------------------------------------------------------------------------

def rotting_oranges(grid: list[list[int]]) -> int:
    """Минуты до порчи всех свежих апельсинов или -1, если это невозможно.

    Каждую минуту все свежие апельсины (1), соседние по стороне с гнилыми (2),
    одновременно становятся гнилыми. 0 — пустая клетка.
    """
    if not grid or not grid[0]:
        return 0
    rows, cols = len(grid), len(grid[0])
    if any(len(row) != cols for row in grid):
        raise ValueError("сетка должна быть прямоугольной")
    for row in grid:
        for value in row:
            if value not in (0, 1, 2):
                raise ValueError("значения сетки должны быть 0, 1 или 2")

    work = [row[:] for row in grid]
    queue: deque[tuple[int, int]] = deque()
    fresh = 0
    for r in range(rows):
        for c in range(cols):
            if work[r][c] == 2:
                queue.append((r, c))
            elif work[r][c] == 1:
                fresh += 1

    if fresh == 0:
        return 0

    minutes = 0
    directions = ((1, 0), (-1, 0), (0, 1), (0, -1))
    while queue and fresh > 0:
        # Обрабатываем ровно один «слой» BFS — одну минуту.
        for _ in range(len(queue)):
            r, c = queue.popleft()
            for dr, dc in directions:
                nr, nc = r + dr, c + dc
                if 0 <= nr < rows and 0 <= nc < cols and work[nr][nc] == 1:
                    work[nr][nc] = 2
                    fresh -= 1
                    queue.append((nr, nc))
        minutes += 1

    return -1 if fresh > 0 else minutes


# --------------------------------------------------------------------------
# Задача 3. Подъём по лестнице
# --------------------------------------------------------------------------

def climb_stairs(n: int) -> int:
    """Число способов подняться на n ступеней шагами +1 или +2.

    ways[0] = 1, ways[1] = 1, ways[k] = ways[k-1] + ways[k-2].
    Время O(n), память O(1).
    """
    if n < 0:
        raise ValueError("n должно быть неотрицательным числом")
    if n <= 1:
        return 1
    prev2, prev1 = 1, 1
    for _ in range(2, n + 1):
        prev2, prev1 = prev1, prev1 + prev2
    return prev1


# --------------------------------------------------------------------------
# Задача 4. Количество палиндромных подстрок
# --------------------------------------------------------------------------

def count_palindromic_substrings(s: str) -> int:
    """Количество подстрок-палиндромов (с учётом позиций).

    Для каждого из 2n-1 центров (n нечётных и n-1 чётных) расширяем
    палиндром влево и вправо, пока символы совпадают.
    Время O(n^2), дополнительная память O(1).
    """
    n = len(s)
    total = 0

    for center in range(n):
        # Нечётная длина: центр — один символ.
        left = right = center
        while left >= 0 and right < n and s[left] == s[right]:
            total += 1
            left -= 1
            right += 1

        # Чётная длина: центр — между center и center+1.
        left, right = center, center + 1
        while left >= 0 and right < n and s[left] == s[right]:
            total += 1
            left -= 1
            right += 1

    return total


# --------------------------------------------------------------------------
# Задача 5. Взрыв шариков (Burst Balloons)
# --------------------------------------------------------------------------

def max_coins(nums: list[int]) -> int:
    """Максимальное число монет при взрыве всех шариков.

    Добавляем фиктивные границы по 1: balloons = [1] + nums + [1].
    dp[i][j] — максимум монет при взрыве всех шариков строго между i и j.
    Если шарик k взрывается последним в интервале (i, j), то к этому
    моменту остались только i, k, j, поэтому его вклад:
        balloons[i] * balloons[k] * balloons[j],
    а до этого независимо взорваны интервалы (i, k) и (k, j):
        dp[i][j] = max_k (dp[i][k] + dp[k][j] + balloons[i]*balloons[k]*balloons[j]).
    Ответ — dp[0][n+1].

    Время O(n^3), память O(n^2).
    """
    values = list(nums)
    n = len(values)
    if n == 0:
        return 0

    balloons = [1] + values + [1]
    size = n + 2
    dp = [[0] * size for _ in range(size)]

    # gap = j - i; минимальный интервал с шариком внутри имеет gap = 2.
    for gap in range(2, size):
        for i in range(size - gap):
            j = i + gap
            best: int | None = None
            for k in range(i + 1, j):
                candidate = (
                    dp[i][k]
                    + dp[k][j]
                    + balloons[i] * balloons[k] * balloons[j]
                )
                if best is None or candidate > best:
                    best = candidate
            assert best is not None
            dp[i][j] = best

    return dp[0][size - 1]


# --------------------------------------------------------------------------
# Эталонные решения для самотестов
# --------------------------------------------------------------------------

def _reference_max_area_dsu(grid: list[list[int]]) -> int:
    """Независимая проверка через систему непересекающихся множеств (DSU)."""
    if not grid or not grid[0]:
        return 0
    rows, cols = len(grid), len(grid[0])
    parent = list(range(rows * cols))
    size = [1] * (rows * cols)

    def find(x: int) -> int:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a: int, b: int) -> None:
        ra, rb = find(a), find(b)
        if ra == rb:
            return
        if size[ra] < size[rb]:
            ra, rb = rb, ra
        parent[rb] = ra
        size[ra] += size[rb]

    for r in range(rows):
        for c in range(cols):
            if grid[r][c] != 1:
                continue
            if r > 0 and grid[r - 1][c] == 1:
                union(r * cols + c, (r - 1) * cols + c)
            if c > 0 and grid[r][c - 1] == 1:
                union(r * cols + c, r * cols + c - 1)

    best = 0
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == 1:
                best = max(best, size[find(r * cols + c)])
    return best


def _brute_rotting_oranges(grid: list[list[int]]) -> int:
    """Независимая пошаговая симуляция без очереди."""
    if not grid or not grid[0]:
        return 0
    rows, cols = len(grid), len(grid[0])
    work = [row[:] for row in grid]

    def has_fresh() -> bool:
        return any(work[r][c] == 1 for r in range(rows) for c in range(cols))

    if not has_fresh():
        return 0
    minutes = 0
    while True:
        to_rot = []
        for r in range(rows):
            for c in range(cols):
                if work[r][c] != 1:
                    continue
                if any(
                    0 <= nr < rows and 0 <= nc < cols and work[nr][nc] == 2
                    for nr, nc in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1))
                ):
                    to_rot.append((r, c))
        if not to_rot:
            break
        for r, c in to_rot:
            work[r][c] = 2
        minutes += 1
    return -1 if has_fresh() else minutes


def _brute_climb_stairs(n: int) -> int:
    if n <= 1:
        return 1
    return _brute_climb_stairs(n - 1) + _brute_climb_stairs(n - 2)


def _brute_palindromic_substrings(s: str) -> int:
    n = len(s)
    total = 0
    for i in range(n):
        for j in range(i + 1, n + 1):
            piece = s[i:j]
            if piece == piece[::-1]:
                total += 1
    return total


def _brute_max_coins(nums: list[int]) -> int:
    @lru_cache(maxsize=None)
    def solve(state: tuple[int, ...]) -> int:
        if not state:
            return 0
        best = None
        for i, value in enumerate(state):
            left = state[i - 1] if i > 0 else 1
            right = state[i + 1] if i + 1 < len(state) else 1
            candidate = left * value * right + solve(state[:i] + state[i + 1 :])
            if best is None or candidate > best:
                best = candidate
        assert best is not None
        return best

    return solve(tuple(nums))


# --------------------------------------------------------------------------
# Самопроверка и демонстрация
# --------------------------------------------------------------------------

def _self_test() -> None:
    rng = random.Random(42)

    # --- Задача 1: максимальная площадь острова ---
    assert max_area_of_island([
        [0, 1, 0, 0, 1],
        [1, 1, 0, 0, 1],
        [0, 0, 1, 0, 0],
        [0, 0, 0, 1, 1],
    ]) == 3
    assert max_area_of_island([[1, 1, 1], [1, 1, 1]]) == 6
    assert max_area_of_island([[1, 0], [0, 1]]) == 1
    assert max_area_of_island([[0, 0], [0, 0]]) == 0
    assert max_area_of_island([]) == 0
    assert max_area_of_island([[]]) == 0
    original = [[1, 1], [0, 1]]
    snapshot = [row[:] for row in original]
    assert max_area_of_island(original) == 3
    assert original == snapshot  # вход не изменяется

    for _ in range(100):
        rows = rng.randint(1, 5)
        cols = rng.randint(1, 5)
        random_grid = [
            [rng.randint(0, 1) for _ in range(cols)] for _ in range(rows)
        ]
        assert max_area_of_island(random_grid) == _reference_max_area_dsu(random_grid), random_grid

    # --- Задача 2: гниющие апельсины ---
    assert rotting_oranges([[2, 1, 1], [1, 1, 0], [0, 1, 1]]) == 4
    assert rotting_oranges([[2, 1, 1], [0, 1, 1], [1, 0, 1]]) == -1
    assert rotting_oranges([[0, 2]]) == 0
    assert rotting_oranges([[2, 0, 0, 2]]) == 0
    assert rotting_oranges([[2]]) == 0
    assert rotting_oranges([[1]]) == -1
    assert rotting_oranges([[2, 1]]) == 1
    assert rotting_oranges([[0, 0], [0, 0]]) == 0
    assert rotting_oranges([]) == 0

    original = [[2, 1, 1], [1, 1, 0], [0, 1, 1]]
    snapshot = [row[:] for row in original]
    assert rotting_oranges(original) == 4
    assert original == snapshot

    for _ in range(200):
        rows = rng.randint(1, 4)
        cols = rng.randint(1, 4)
        random_grid = [
            [rng.randint(0, 2) for _ in range(cols)] for _ in range(rows)
        ]
        assert rotting_oranges(random_grid) == _brute_rotting_oranges(random_grid), random_grid

    # --- Задача 3: лестница ---
    known_stairs = [1, 1, 2, 3, 5, 8, 13, 21, 34, 55, 89]
    for n, expected in enumerate(known_stairs):
        assert climb_stairs(n) == expected, n
    for n in range(18):
        assert climb_stairs(n) == _brute_climb_stairs(n), n
    for n in range(2, 80):
        assert climb_stairs(n) == climb_stairs(n - 1) + climb_stairs(n - 2), n
    try:
        climb_stairs(-1)
    except ValueError:
        pass
    else:
        raise AssertionError("отрицательное n должно бросать ValueError")

    # --- Задача 4: палиндромные подстроки ---
    assert count_palindromic_substrings("abc") == 3
    assert count_palindromic_substrings("aaa") == 6
    assert count_palindromic_substrings("abba") == 6
    assert count_palindromic_substrings("") == 0
    assert count_palindromic_substrings("a") == 1
    assert count_palindromic_substrings("racecar") == 10  # 7 односимвольных + 3 длиннее
    for _ in range(120):
        length = rng.randint(0, 10)
        text = "".join(rng.choice("abc") for _ in range(length))
        assert count_palindromic_substrings(text) == _brute_palindromic_substrings(text), text

    # --- Задача 5: взрыв шариков ---
    assert max_coins([3, 1, 5, 8]) == 167
    assert max_coins([1, 5]) == 10
    assert max_coins([5]) == 5
    assert max_coins([]) == 0
    assert max_coins([1, 1, 1, 1, 1]) == 5
    assert max_coins([0, 0, 0]) == 0
    for _ in range(100):
        length = rng.randint(0, 7)
        values = [rng.randint(0, 10) for _ in range(length)]
        assert max_coins(values) == _brute_max_coins(values), values

    print("KT6 self-tests: ok")


def _demo() -> None:
    print("\n--- КТ6. Задача 1: максимальная площадь острова ---")
    island_grid = [
        [0, 1, 0, 0, 1],
        [1, 1, 0, 0, 1],
        [0, 0, 1, 0, 0],
        [0, 0, 0, 1, 1],
    ]
    for row in island_grid:
        print("  " + " ".join(map(str, row)))
    print("  максимальная площадь:", max_area_of_island(island_grid))

    print("\n--- КТ6. Задача 2: гниющие апельсины ---")
    oranges_grid = [
        [2, 1, 1],
        [1, 1, 0],
        [0, 1, 1],
    ]
    for row in oranges_grid:
        print("  " + " ".join(map(str, row)))
    print("  минут до порчи всех:", rotting_oranges(oranges_grid))
    print("  невозможный случай:", rotting_oranges([[2, 1, 1], [0, 1, 1], [1, 0, 1]]))

    print("\n--- КТ6. Задача 3: подъём по лестнице ---")
    print("  n:      ", " ".join(f"{n:>4}" for n in range(11)))
    print("  способов:", " ".join(f"{climb_stairs(n):>4}" for n in range(11)))

    print("\n--- КТ6. Задача 4: палиндромные подстроки ---")
    for text in ("abc", "aaa", "abba", "racecar"):
        print(f"  {text!r}: {count_palindromic_substrings(text)}")

    print("\n--- КТ6. Задача 5: взрыв шариков ---")
    for values in ([3, 1, 5, 8], [1, 5], [5], []):
        print(f"  {values}: {max_coins(values)}")


if __name__ == "__main__":
    _self_test()
    _demo()
