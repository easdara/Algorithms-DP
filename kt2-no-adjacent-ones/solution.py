"""КТ2. Одномерное ДП: последовательности нулей и единиц без двух единиц подряд.

Задача 1. Посчитать число последовательностей нулей и единиц длины n,
в которых не встречаются две идущие подряд единицы.

Обозначим ответ для длины n через K_n. Тогда:
    K_0 = 1  (пустая последовательность),
    K_1 = 2  (0 и 1),
    K_2 = 3  (00, 01, 10),
    K_n = K_{n-1} + K_{n-2}  при n >= 2.

Почему так: если последовательность заканчивается на 0, перед ним может
стоять любая правильная последовательность длины n-1 (K_{n-1} вариантов).
Если она заканчивается на 1, то предыдущий символ обязан быть 0, а первые
n-2 символов — любая правильная последовательность длины n-2 (K_{n-2}).
Значит, K_n — это числа Фибоначчи со сдвигом: K_n = F_{n+2}.

Время O(n), дополнительная память O(1).
"""

from __future__ import annotations

import itertools
import random


def count_binary_strings(n: int) -> int:
    """Число двоичных строк длины n без подряд идущих единиц (n >= 0)."""
    if n < 0:
        raise ValueError("n должно быть неотрицательным числом")
    if n == 0:
        return 1
    if n == 1:
        return 2

    k_minus_2, k_minus_1 = 1, 2  # K_0, K_1
    for _ in range(2, n + 1):
        k_minus_2, k_minus_1 = k_minus_1, k_minus_1 + k_minus_2
    return k_minus_1


# --------------------------------------------------------------------------
# Самопроверка и демонстрация
# --------------------------------------------------------------------------

def _brute_force(n: int) -> int:
    """Полный перебор всех 2^n строк — только для маленьких n в тестах."""
    return sum(
        1
        for bits in itertools.product("01", repeat=n)
        if "11" not in "".join(bits)
    )


def _self_test() -> None:
    # Известные значения: K_0..K_10 = F_2..F_12
    expected = [1, 2, 3, 5, 8, 13, 21, 34, 55, 89, 144]
    for n, value in enumerate(expected):
        assert count_binary_strings(n) == value, (n, count_binary_strings(n), value)

    # Для n >= 2 выполняется рекуррентное соотношение K_n = K_{n-1} + K_{n-2}
    for n in range(2, 60):
        assert (
            count_binary_strings(n)
            == count_binary_strings(n - 1) + count_binary_strings(n - 2)
        ), n

    # Сверка с полным перебором для n = 0..12
    for n in range(13):
        assert count_binary_strings(n) == _brute_force(n), n

    # K_n = F_{n+2}: проверяем через отдельный эталонный подсчёт Фибоначчи
    def fib(k: int) -> int:
        a, b = 0, 1
        for _ in range(k):
            a, b = b, a + b
        return a

    for n in (0, 1, 2, 5, 10, 33, 50, 100):
        assert count_binary_strings(n) == fib(n + 2), n

    # Ошибочные входы
    for bad in (-1, -100):
        try:
            count_binary_strings(bad)
        except ValueError:
            pass
        else:
            raise AssertionError(f"count_binary_strings({bad}) должен бросать ValueError")

    print("KT2 self-tests: ok")


def _demo() -> None:
    print("\n--- КТ2. Длина -> число последовательностей без «11» ---")
    for n in range(11):
        print(f"  n = {n:>2}: {count_binary_strings(n)}")

    print("\nВсе правильные строки длины 4 (их 8):")
    good = [
        "".join(bits)
        for bits in itertools.product("01", repeat=4)
        if "11" not in "".join(bits)
    ]
    print("  " + ", ".join(good))
    print(f"  count_binary_strings(100) = {count_binary_strings(100)}")


if __name__ == "__main__":
    _self_test()
    _demo()
