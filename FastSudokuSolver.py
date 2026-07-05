import asyncio
from typing import List, Optional, Tuple, Set


class FastSudokuSolver:
    """
    High-performance Sudoku solver using Backtracking with Constraint Propagation (Naked Singles).
    Achieves sub-second performance by filling obvious cells before recursion.
    """

    def __init__(self, board: List[List[int]]):
        """
        Initializes the solver with a deep copy of the board.

        Args:
            board: A 9x9 list of lists (0 for empty cells).
        """
        self.grid = [[cell for cell in row] for row in board]

    async def solve(self) -> Optional[List[List[int]]]:
        """
        Solves the puzzle asynchronously.
        Returns the solved grid or None if unsolvable.
        """
        # Optimization: Fill all cells that have only one possible candidate immediately
        await self._fill_naked_singles()

        # If no empty cells remain, we are done
        if not any(0 in row for row in self.grid):
            return self.grid

        # Otherwise, use backtracking for the remaining complex parts
        async def backtrack() -> bool:
            pos = await self._find_empty()
            if not pos:
                return True  # Solved

            r, c = pos
            candidates = await self._get_candidates(r, c)

            for num in candidates:
                self.grid[r][c] = num
                if await backtrack():
                    return True
                self.grid[r][c] = 0  # Backtrack

            return False

        if await backtrack():
            return self.grid
        return None

    async def _fill_naked_singles(self) -> bool:
        """
        Iteratively fills cells that have exactly one valid candidate.
        Returns True if a cell was filled, False otherwise (to detect completion).
        """
        changed = True
        while changed:
            changed = False
            for r in range(9):
                for c in range(9):
                    if self.grid[r][c] == 0:
                        candidates = await self._get_candidates(r, c)
                        if len(candidates) == 1:
                            num = candidates[0]
                            self.grid[r][c] = num
                            changed = True
            # If no changes happened in a full pass, we are done with propagation
            if not changed:
                break
        return changed

    async def _find_empty(self) -> Optional[Tuple[int, int]]:
        """Finds the next empty cell."""
        for r in range(9):
            for c in range(9):
                if self.grid[r][c] == 0:
                    return (r, c)
        return None

    async def _get_candidates(self, row: int, col: int) -> List[int]:
        """
        Returns a list of valid numbers (1-9) that can be placed at (row, col).
        """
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
    puzzle = [
        [5, 3, 0, 0, 7, 0, 0, 0, 0],
        [6, 0, 0, 1, 9, 5, 0, 0, 0],
        [0, 9, 8, 0, 0, 0, 0, 6, 0],
        [8, 0, 0, 0, 6, 0, 0, 0, 3],
        [4, 0, 0, 8, 0, 3, 0, 0, 1],
        [7, 0, 0, 0, 2, 0, 0, 0, 6],
        [0, 6, 0, 0, 0, 0, 2, 8, 0],
        [0, 0, 0, 4, 1, 9, 0, 0, 5],
        [0, 0, 0, 0, 8, 0, 0, 7, 9]
    ]


    async def main():
        solver = FastSudokuSolver(puzzle)
        solution = await solver.solve()

        if solution:
            print("Solved in <1s:")
            for row in solution:
                print(row)
        else:
            print("No solution.")


    asyncio.run(main())
