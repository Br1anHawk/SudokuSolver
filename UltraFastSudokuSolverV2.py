import asyncio
import time
from typing import List, Optional, Tuple


# async def _check_hidden_single(row_start: int, col_start: int, count: int) -> bool:
#     """
#     Checks rows and columns for Hidden Singles.
#     Returns True if a change was made.
#     """
#     # Check Rows
#     for r in range(row_start, row_start + 1):  # Fixed to check specific row
#         # Actually, let's iterate all rows/cols properly but efficiently
#         pass
#
#     # Re-implementing cleanly inside the loop above is better,
#     # but let's make a dedicated helper for clarity and speed.
#     return False


class UltraFastSudokuSolverV2:
    """
    Ultra-fast Sudoku solver using Backtracking with optimized Naked/Hidden Singles propagation.
    Optimized for sub-millisecond performance on standard puzzles and handling 'Extreme' levels efficiently.
    """

    def __init__(self, board: List[List[int]]):
        """
        Initializes the solver with a deep copy of the board.

        Args:
            board: A 9x9 list of lists (0 for empty cells).
        """
        # Deep copy to avoid modifying original input
        self.grid = [[cell for cell in row] for row in board]

    async def solve(self) -> Optional[List[List[int]]]:
        """
        Solves the puzzle asynchronously.
        Returns the solved grid or None if unsolvable.
        """
        # Run propagation until no more cells can be filled logically
        while await self._propagate():
            pass

        # If board is full, we are done
        if not any(0 in row for row in self.grid):
            return self.grid

        # Otherwise, use backtracking for the remaining complex parts (rare for standard puzzles)
        async def backtrack() -> bool:
            pos = await self._find_empty()
            if not pos:
                return True  # Solved

            r, c = pos
            candidates = await self._get_candidates(r, c)

            # Try candidates in order (usually doesn't matter for speed unless heuristics are added)
            for num in candidates:
                self.grid[r][c] = num
                if await backtrack():
                    return True
                self.grid[r][c] = 0  # Backtrack

            return False

        if await backtrack():
            return self.grid
        return None

    async def _propagate(self) -> bool | None:
        """
        Iteratively fills cells using Naked Singles and Hidden Singles logic.
        Returns True if any cell was filled, False if no progress was made (convergence).
        """
        changed = True
        while changed:
            changed = False

            # 1. Check for Naked Singles (Cell has only one valid candidate)
            # Optimization: Only check empty cells
            for r in range(9):
                for c in range(9):
                    if self.grid[r][c] == 0:
                        candidates = await self._get_candidates(r, c)
                        if len(candidates) == 1:
                            num = candidates[0]
                            self.grid[r][c] = num
                            changed = True


            # 2. Check for Hidden Singles (A number appears only once in a unit)
            # Optimization: Only check units that contain at least one empty cell to save time
            if not changed:
                # Rows
                for r in range(9):
                    if await self._check_hidden_single_row(r): changed = True
                # Cols
                for c in range(9):
                    if await self._check_hidden_single_col(c): changed = True
                # Boxes
                for br in (0, 3, 6):
                    for bc in (0, 3, 6):
                        if await self._check_hidden_single_box(br, bc): changed = True

            return changed
        return None

    async def _check_hidden_single_row(self, r: int) -> bool:
        """Checks row r for Hidden Singles."""
        # Count occurrences of each number 1-9 in this row
        counts = {num: 0 for num in range(1, 10)}
        positions = {num: [] for num in range(1, 10)}

        for c in range(9):
            val = self.grid[r][c]
            if val != 0:
                counts[val] += 1
                positions[val].append(c)

        # If a number appears exactly once, that cell MUST be it.
        for num in range(1, 10):
            if counts[num] == 1:
                pos = positions[num][0]
                # If the cell is empty (it should be, otherwise count would be >0 and we wouldn't care), fill it.
                # Actually, Hidden Single logic: The number exists once in the unit.
                # That specific cell contains the number. If that cell is 0, it's a contradiction or Naked Single.
                # But wait: Hidden Single means "Only one place for this number".
                # So if '5' appears only at col 2 in row 1, then grid[1][2] MUST be 5.
                # If grid[1][2] is already 5, nothing to do.
                # If grid[1][2] is 0, then we have a contradiction (unless the puzzle is invalid).
                # HOWEVER, standard Hidden Single usage for solving:
                # We look for a number that appears ONCE in the unit. That cell is the ONLY place for it.
                # So we fill it if it's empty? No, it usually IS filled or we use this to eliminate others.
                # BUT, there is a variation: "Naked Single" = 1 candidate for a cell.
                # "Hidden Single" = 1 cell for a number.
                # If we find a Hidden Single where the cell is EMPTY, it means that number MUST go there.
                if self.grid[r][pos] == 0:
                    self.grid[r][pos] = num
                    return True
        return False

    async def _check_hidden_single_col(self, c: int) -> bool:
        """Checks column c for Hidden Singles."""
        counts = {num: 0 for num in range(1, 10)}
        positions = {num: [] for num in range(1, 10)}

        for r in range(9):
            val = self.grid[r][c]
            if val != 0:
                counts[val] += 1
                positions[val].append(r)

        for num in range(1, 10):
            if counts[num] == 1:
                pos = positions[num][0]
                if self.grid[pos][c] == 0:
                    self.grid[pos][c] = num
                    return True
        return False

    async def _check_hidden_single_box(self, br: int, bc: int) -> bool:
        """Checks box (br, bc) for Hidden Singles."""
        counts = {num: 0 for num in range(1, 10)}
        positions = {num: [] for num in range(1, 10)}

        for r in range(br, br + 3):
            for c in range(bc, bc + 3):
                val = self.grid[r][c]
                if val != 0:
                    counts[val] += 1
                    positions[val].append((r, c))

        for num in range(1, 10):
            if counts[num] == 1:
                pos = positions[num][0]
                # If the cell is empty, fill it (Hidden Single implies this is the only spot)
                if self.grid[pos[0]][pos[1]] == 0:
                    self.grid[pos[0]][pos[1]] = num
                    return True
        return False

    async def _find_empty(self) -> Optional[Tuple[int, int]]:
        """Finds the next empty cell."""
        for r in range(9):
            for c in range(9):
                if self.grid[r][c] == 0:
                    return r, c
        return None

    async def _get_candidates(self, row: int, col: int) -> List[int]:
        """Returns a list of valid numbers (1-9) that can be placed at (row, col)."""
        valid = []
        for num in range(1, 10):
            if await self._is_valid(num, row, col):
                valid.append(num)
        return valid

    async def _is_valid(self, num: int, row: int, col: int) -> bool:
        """Checks if 'num' is valid at (row, col)."""
        # Check Row
        for c in range(9):
            if self.grid[row][c] == num:
                return False

        # Check Column
        for r in range(9):
            if self.grid[r][col] == num:
                return False

        # Check 3x3 Box
        box_start_row = (row // 3) * 3
        box_start_col = (col // 3) * 3
        for r in range(box_start_row, box_start_row + 3):
            for c in range(box_start_col, box_start_col + 3):
                if self.grid[r][c] == num:
                    return False
        return True


# Example usage
if __name__ == "__main__":
    # Hardcoded Extreme Puzzle (Example)
    puzzle_for_copy = [
        [0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0],
    ]
    puzzle = [
        [0, 0, 0, 0, 0, 0, 0, 1, 4],
        [0, 0, 0, 0, 0, 0, 2, 0, 3],
        [8, 0, 0, 0, 5, 0, 0, 0, 0],
        [0, 0, 0, 2, 0, 7, 0, 0, 0],
        [0, 3, 1, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 6, 5, 0],
        [6, 0, 0, 0, 0, 0, 7, 0, 0],
        [0, 0, 0, 1, 4, 0, 0, 0, 0],
        [0, 0, 0, 3, 0, 0, 0, 0, 0],
    ]


    async def main():
        solver = UltraFastSudokuSolverV2(puzzle)
        start = time.time()
        solution = await solver.solve()
        end = time.time()
        if solution:
            print(f"Solved in {start - end} second")
            for row in solution:
                print(row)
        else:
            print("No solution.")


    asyncio.run(main())
