import asyncio
import time
from concurrent.futures import ProcessPoolExecutor


class BitMaskSudokuSolver:
    """Быстрый асинхронный решатель судоку 9x9.

    Вход/выход: list[list[int]] 9x9, где 0 - пустая клетка.

    Скорость обеспечивается битовыми масками строк/столбцов/боксов
    и эвристикой MRV (Minimum Remaining Values) при переборе.
    asyncio используется для неблокирующего запуска решения и для
    конкурентного/параллельного решения нескольких судоку сразу
    (через ProcessPoolExecutor - реальный параллелизм на CPU).
    """

    FULL_MASK = 0x1FF  # 9 бит - биты 0..8 соответствуют цифрам 1..9

    __slots__ = ("grid", "rows", "cols", "boxes", "empties")

    def __init__(self, grid):
        self._validate(grid)
        self.grid = [row[:] for row in grid]
        self.rows = [0] * 9
        self.cols = [0] * 9
        self.boxes = [0] * 9
        self.empties = []

        for r in range(9):
            for c in range(9):
                v = self.grid[r][c]
                if v:
                    bit = 1 << (v - 1)
                    self.rows[r] |= bit
                    self.cols[c] |= bit
                    self.boxes[(r // 3) * 3 + c // 3] |= bit
                else:
                    self.empties.append((r, c))

    # ---------- валидация и форматирование ----------

    @staticmethod
    def _validate(grid):
        if len(grid) != 9 or any(len(row) != 9 for row in grid):
            raise ValueError("Судоку должно быть массивом 9x9")
        for row in grid:
            for v in row:
                if not isinstance(v, int) or not (0 <= v <= 9):
                    raise ValueError("Значения клеток должны быть целыми числами 0..9")

    @staticmethod
    def to_str(grid) -> str:
        return "\n".join(" ".join(str(v) for v in row) for row in grid)

    # ---------- синхронное решение (ядро) ----------

    def solve(self) -> bool:
        """Решает судоку на месте (self.grid). Возвращает True, если решено."""
        return self._backtrack()

    def _backtrack(self) -> bool:
        if not self.empties:
            return True

        # MRV: ищем пустую клетку с минимумом кандидатов
        best_i = -1
        best_mask = 0
        best_count = 10

        for i, (r, c) in enumerate(self.empties):
            b = (r // 3) * 3 + c // 3
            mask = self.FULL_MASK & ~(self.rows[r] | self.cols[c] | self.boxes[b])
            cnt = mask.bit_count()
            if cnt == 0:
                return False  # тупик - откатываемся
            if cnt < best_count:
                best_count = cnt
                best_i = i
                best_mask = mask
                if cnt == 1:
                    break  # быстрее уже не найти

        r, c = self.empties[best_i]
        b = (r // 3) * 3 + c // 3

        # O(1) удаление из списка пустых клеток (swap-pop)
        last = self.empties[-1]
        self.empties[best_i] = last
        self.empties.pop()

        mask = best_mask
        while mask:
            bit = mask & (-mask)
            mask ^= bit
            v = bit.bit_length()

            self.grid[r][c] = v
            self.rows[r] |= bit
            self.cols[c] |= bit
            self.boxes[b] |= bit

            if self._backtrack():
                return True

            # откат
            self.rows[r] ^= bit
            self.cols[c] ^= bit
            self.boxes[b] ^= bit
            self.grid[r][c] = 0

        self.empties.append((r, c))
        return False

    # ---------- вспомогательное для мультипроцессности ----------

    @staticmethod
    def _solve_sync(grid):
        """Отдельная точка входа для запуска в другом процессе/потоке.

        Должна быть picklable, поэтому staticmethod, а не bound-метод.
        """
        solver = BitMaskSudokuSolver(grid)
        t0 = time.perf_counter()
        ok = solver.solve()
        dt = time.perf_counter() - t0
        return (solver.grid if ok else None), dt

    # ---------- асинхронные методы ----------

    @classmethod
    async def solve_async(cls, grid, executor=None):
        """Асинхронно решает одно судоку, не блокируя event loop.

        grid: list[list[int]] 9x9, 0 - пустая клетка.
        Возвращает (result, elapsed_seconds), result - list[list[int]] или None.
        """
        loop = asyncio.get_running_loop()
        return await loop.run_in_executor(executor, cls._solve_sync, grid)

    @classmethod
    async def solve_many_async(cls, grids, use_processes: bool = True):
        """Конкурентно решает несколько судоку.

        grids: список массивов 9x9 (list[list[list[int]]]).
        use_processes=True даёт реальный параллелизм на разных ядрах CPU.
        """
        if use_processes:
            with ProcessPoolExecutor() as pool:
                tasks = [cls.solve_async(g, pool) for g in grids]
                return await asyncio.gather(*tasks)
        else:
            tasks = [cls.solve_async(g) for g in grids]
            return await asyncio.gather(*tasks)


async def main():
    # "Мировой рекорд сложности" судоку (Arto Inkala, 2012) - эталонный "extreme"
    extreme_puzzle = [
        [8, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 3, 6, 0, 0, 0, 0, 0],
        [0, 7, 0, 0, 9, 0, 2, 0, 0],
        [0, 5, 0, 0, 0, 7, 0, 0, 0],
        [0, 0, 0, 0, 4, 5, 7, 0, 0],
        [0, 0, 0, 1, 0, 0, 0, 3, 0],
        [0, 0, 1, 0, 0, 0, 0, 6, 8],
        [0, 0, 8, 5, 0, 0, 0, 1, 0],
        [0, 9, 0, 0, 0, 0, 4, 0, 0],
    ]

    print("=== Решение одного экстремального судоку ===")
    result, dt = await BitMaskSudokuSolver.solve_async(extreme_puzzle)
    if result:
        print(BitMaskSudokuSolver.to_str(result))
        print(f"\nВремя решения: {dt * 1000:.3f} мс")
        print(f"\nРезультат как массив:\n{result}")
    else:
        print("Решение не найдено")

    print("\n=== Параллельное решение 8 копий этого судоку (ProcessPoolExecutor) ===")
    t0 = time.perf_counter()
    results = await BitMaskSudokuSolver.solve_many_async([extreme_puzzle] * 8, use_processes=True)
    total = time.perf_counter() - t0
    for i, (grid, dt) in enumerate(results, 1):
        status = "OK" if grid else "FAIL"
        print(f"  Судоку #{i}: {status}, {dt * 1000:.3f} мс")
    print(f"Суммарное время (с накладными расходами на процессы): {total * 1000:.3f} мс")


if __name__ == "__main__":
    asyncio.run(main())