"""КТ1. Динамическое программирование: числа Фибоначчи и количество маршрутов в DAG.

Задание на платформе: «Программно реализовать алгоритм, любой из двух на выбор».
В файле реализованы оба варианта, чтобы преподаватель мог спросить любой:

1. fibonacci(n) — F_n за O(n) времени и O(1) памяти.
2. count_paths_dag(graph, start, end) — число маршрутов в ориентированном
   ациклическом графе за O(V + E) времени.

Рекуррентная формула для маршрутов (как на слайде):
    F(x) = sum F(i) * A[i][x]
где A — матрица смежности, F(i) — число маршрутов из start в i.
На практике удобнее идти по топологическому порядку и «раздавать» F(u)
вперёд по исходящим рёбрам: если из u есть ребро в v, то F(v) += F(u).
"""

from __future__ import annotations

import random
from collections import deque


# --------------------------------------------------------------------------
# Вариант 1. Числа Фибоначчи
# --------------------------------------------------------------------------

def fibonacci(n: int) -> int:
    """Вернуть F_n: F_0 = 0, F_1 = 1, F_n = F_{n-1} + F_{n-2} (n >= 0).

    Итеративный вариант снизу вверх: храним только два последних значения.
    Время O(n), дополнительная память O(1).
    """
    if n < 0:
        raise ValueError("n должно быть неотрицательным числом")
    previous, current = 0, 1
    for _ in range(n):
        previous, current = current, previous + current
    return previous


def fibonacci_recursive(n: int) -> int:
    """Наивная рекурсия из слайда — только для сравнения на маленьких n.

    Время O(2^n): одни и те же подзадачи пересчитываются много раз.
    """
    if n < 0:
        raise ValueError("n должно быть неотрицательным числом")
    if n <= 1:
        return n
    return fibonacci_recursive(n - 1) + fibonacci_recursive(n - 2)


# --------------------------------------------------------------------------
# Вариант 2. Количество маршрутов в ациклическом ориентированном графе
# --------------------------------------------------------------------------

def _normalize_graph(graph: dict) -> tuple[dict, list]:
    """Копия графа без параллельных рёбер + список всех вершин."""
    adjacency: dict = {
        vertex: list(dict.fromkeys(neighbors))
        for vertex, neighbors in graph.items()
    }
    vertices = list(adjacency)
    known = set(vertices)
    extra: list = []
    for neighbors in adjacency.values():
        for neighbor in neighbors:
            if neighbor not in known:
                known.add(neighbor)
                extra.append(neighbor)
    vertices.extend(extra)
    for vertex in extra:
        adjacency[vertex] = []
    return adjacency, vertices


def count_paths_dag(graph: dict, start, end) -> int:
    """Число различных маршрутов из start в end в ориентированном DAG.

    graph — словарь смежности: {вершина: [соседи по исходящим рёбрам]}.
    Вершины, которые встречаются только как соседи, добавляются автоматически.
    Параллельные рёбра (одинаковые соседи в списке) считаются одним ребром.

    Алгоритм:
      1. Топологическая сортировка (алгоритм Кана) — за O(V + E).
      2. DP по топологическому порядку: ways[start] = 1,
         для каждого ребра u -> v: ways[v] += ways[u].
    Время O(V + E), память O(V + E).

    Если в графе есть цикл, бросает ValueError: для циклического графа
    число маршрутов может быть бесконечным, условие задачи требует DAG.
    """
    adjacency, vertices = _normalize_graph(graph)
    known = set(vertices)

    if start not in known or end not in known:
        return 0

    indegree = {vertex: 0 for vertex in vertices}
    for vertex in vertices:
        for neighbor in adjacency[vertex]:
            indegree[neighbor] += 1

    queue = deque(v for v in vertices if indegree[v] == 0)
    topological_order: list = []
    while queue:
        vertex = queue.popleft()
        topological_order.append(vertex)
        for neighbor in adjacency[vertex]:
            indegree[neighbor] -= 1
            if indegree[neighbor] == 0:
                queue.append(neighbor)

    if len(topological_order) != len(vertices):
        raise ValueError("граф содержит цикл: условие задачи требует ациклический граф")

    ways = {vertex: 0 for vertex in vertices}
    ways[start] = 1
    for vertex in topological_order:
        if ways[vertex] == 0:
            continue
        for neighbor in adjacency[vertex]:
            ways[neighbor] += ways[vertex]

    return ways[end]


def count_paths_ways(graph: dict, start, end) -> dict:
    """Вспомогательная функция для демонстрации: все значения F(x)."""
    adjacency, vertices = _normalize_graph(graph)
    known = set(vertices)

    if start not in known or end not in known:
        return {}

    indegree = {vertex: 0 for vertex in vertices}
    for vertex in vertices:
        for neighbor in adjacency[vertex]:
            indegree[neighbor] += 1

    queue = deque(v for v in vertices if indegree[v] == 0)
    order = []
    while queue:
        vertex = queue.popleft()
        order.append(vertex)
        for neighbor in adjacency[vertex]:
            indegree[neighbor] -= 1
            if indegree[neighbor] == 0:
                queue.append(neighbor)
    if len(order) != len(vertices):
        raise ValueError("граф содержит цикл")

    ways = {vertex: 0 for vertex in vertices}
    ways[start] = 1
    for vertex in order:
        for neighbor in adjacency[vertex]:
            ways[neighbor] += ways[vertex]
    return ways


# --------------------------------------------------------------------------
# Самопроверка и демонстрация
# --------------------------------------------------------------------------

# Граф со слайда «Задача о количестве маршрутов»:
# A -> B, C, D;  B -> C, D, E;  C -> D, E, F;
# D -> E, F, G; E -> F, G;      F -> G;  G — сток.
SLIDE_GRAPH = {
    "A": ["B", "C", "D"],
    "B": ["C", "D", "E"],
    "C": ["D", "E", "F"],
    "D": ["E", "F", "G"],
    "E": ["F", "G"],
    "F": ["G"],
    "G": [],
}


def _reference_paths_by_dfs(graph: dict, start, end) -> int:
    """Независимая эталонная проверка: перебор всех путей DFS (для малых DAG)."""
    adjacency = {u: list(dict.fromkeys(vs)) for u, vs in graph.items()}
    count = 0

    def dfs(vertex, visited: frozenset) -> None:
        nonlocal count
        if vertex == end:
            count += 1
            return
        for neighbor in adjacency.get(vertex, []):
            assert neighbor not in visited, "граф не ациклический"
            dfs(neighbor, visited | {neighbor})

    dfs(start, frozenset({start}))
    return count


def _self_test() -> None:
    # --- Фибоначчи: известные значения и совпадение с наивной рекурсией ---
    known = [0, 1, 1, 2, 3, 5, 8, 13, 21, 34, 55, 89, 144, 233, 377, 610]
    for n, expected in enumerate(known):
        assert fibonacci(n) == expected, (n, fibonacci(n), expected)
    for n in range(18):
        assert fibonacci(n) == fibonacci_recursive(n), n
    assert fibonacci(100) == 354224848179261915075
    for n in range(2, 40):
        assert fibonacci(n) == fibonacci(n - 1) + fibonacci(n - 2), n
    for bad in (-1, -10):
        try:
            fibonacci(bad)
        except ValueError:
            pass
        else:
            raise AssertionError(f"fibonacci({bad}) должен бросать ValueError")

    # --- Маршруты: пример со слайда ---
    assert count_paths_dag(SLIDE_GRAPH, "A", "G") == 24
    ways = count_paths_ways(SLIDE_GRAPH, "A", "G")
    assert [ways[v] for v in "ABCDEFG"] == [1, 1, 2, 4, 7, 13, 24]

    # --- Простые случаи ---
    assert count_paths_dag({"A": ["B"], "B": ["C"], "C": []}, "A", "C") == 1
    assert count_paths_dag({"A": ["B", "C"], "B": ["D"], "C": ["D"], "D": []}, "A", "D") == 2
    assert count_paths_dag({"A": ["B"], "B": []}, "A", "A") == 1
    assert count_paths_dag({"A": ["B"], "B": []}, "A", "Z") == 0
    assert count_paths_dag({}, "A", "B") == 0
    assert count_paths_dag({"A": ["B", "B"], "B": []}, "A", "B") == 1  # дубликат ребра
    # Вершина, встречающаяся только как сосед, тоже учитывается.
    assert count_paths_dag({"A": ["B"]}, "A", "B") == 1

    # --- Циклы должны обнаруживаться ---
    for cyclic in (
        {"A": ["B"], "B": ["A"]},
        {"A": ["B"], "B": ["C"], "C": ["A"]},
        {"A": ["A"]},
    ):
        try:
            count_paths_dag(cyclic, "A", "B" if "B" in cyclic else "A")
        except ValueError:
            pass
        else:
            raise AssertionError(f"цикл не обнаружен: {cyclic}")

    # --- Случайные DAG: сверка с независимым DFS-перебором ---
    rng = random.Random(42)
    for _ in range(250):
        n = rng.randint(2, 9)
        graph = {i: [] for i in range(n)}
        for u in range(n):
            for v in range(u + 1, n):
                if rng.random() < 0.35:
                    graph[u].append(v)
        expected = _reference_paths_by_dfs(graph, 0, n - 1)
        assert count_paths_dag(graph, 0, n - 1) == expected, graph

    print("KT1 self-tests: ok")


def _demo() -> None:
    print("\n--- КТ1. Числа Фибоначчи (итеративное DP) ---")
    print("  n:   " + " ".join(f"{n:>4}" for n in range(11)))
    print("  F_n: " + " ".join(f"{fibonacci(n):>4}" for n in range(11)))

    print("\n--- КТ1. Маршруты в графе со слайда ---")
    ways = count_paths_ways(SLIDE_GRAPH, "A", "G")
    for vertex in "ABCDEFG":
        incoming = [u for u, neighbors in SLIDE_GRAPH.items() if vertex in neighbors]
        if vertex == "A":
            formula = "1 (базовый случай)"
        else:
            formula = " + ".join(str(ways[u]) for u in incoming) or "0"
        print(f"  F({vertex}) = {formula} = {ways[vertex]}")
    print(f"  Ответ: число маршрутов из A в G равно {count_paths_dag(SLIDE_GRAPH, 'A', 'G')}.")


if __name__ == "__main__":
    _self_test()
    _demo()
