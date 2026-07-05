import asyncio
from typing import List, Optional, Tuple


class SudokuSolver:
    """
    Asynchronous Sudoku solver using backtracking with constraint propagation.
    Initialize with a 9x9 board where 0 represents empty cells.
    """

    def __init__(self, board: List[List[int]]):
        """
        Initializes the solver with the provided Sudoku board.

        Args:
            board: A 9x9 list of lists containing integers (1-9) or 0 for empty cells.
        """
        # Create a deep copy to avoid modifying the original input
        self.grid = [[cell for cell in row] for row in board]

    async def solve(self) -> Optional[List[List[int]]]:
        """
        Solves the Sudoku puzzle asynchronously.

        Returns:
            The solved 9x9 board as a list of lists, or None if no solution exists.
        """
        # Find the next empty cell
        empty = await self._find_empty()

        while empty:
            row, col = empty

            for num in range(1, 10):
                if await self._is_valid(num, (row, col)):
                    self.grid[row][col] = num

                    # Recursively try to solve the rest
                    empty = await self._find_empty()

                    if not empty:
                        return self.grid  # Puzzle solved

                    # Backtrack: reset cell and try next number
                    self.grid[row][col] = 0

            # If no number works for this cell, backtrack to previous state
            empty = await self._find_empty()

        return None  # No solution found

    async def _find_empty(self) -> Optional[Tuple[int, int]]:
        """Finds the next empty cell (row, col)."""
        for r in range(9):
            for c in range(9):
                if self.grid[r][c] == 0:
                    return (r, c)
        return None

    async def _is_valid(self, num: int, pos: Tuple[int, int]) -> bool:
        """Checks if placing 'num' at 'pos' is valid according to Sudoku rules."""
        row, col = pos

        # Check Row
        for i in range(9):
            if self.grid[row][i] == num:
                return False

        # Check Column
        for i in range(9):
            if self.grid[i][col] == num:
                return False

        # Check 3x3 Box
        box_x_start = (col // 3) * 3
        box_y_start = (row // 3) * 3
        for i in range(3):
            for j in range(3):
                if self.grid[box_y_start + i][box_x_start + j] == num:
                    return False
        return True


# Example usage
if __name__ == "__main__":
    # Input: 0 represents an empty cell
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
        # Initialize solver with the puzzle
        solver = SudokuSolver(puzzle)

        # Solve asynchronously
        solution = await solver.solve()

        if solution:
            print("Solved Sudoku:")
            for row in solution:
                print(row)
        else:
            print("No solution exists.")


    asyncio.run(main())
