"""Board state for Gomoku."""

from __future__ import annotations

from . import BLACK, BOARD_SIZE, EMPTY, WHITE


class Board:
    """A square Gomoku board."""

    def __init__(self, size: int = BOARD_SIZE) -> None:
        if size <= 0:
            raise ValueError("board size must be positive")
        self.size = size
        self.grid = [[EMPTY for _ in range(size)] for _ in range(size)]

    def in_bounds(self, row: int, col: int) -> bool:
        """Return whether the coordinate is inside the board."""
        return 0 <= row < self.size and 0 <= col < self.size

    def get(self, row: int, col: int) -> int:
        """Return the stone at a coordinate."""
        if not self.in_bounds(row, col):
            raise IndexError(f"coordinate out of bounds: ({row}, {col})")
        return self.grid[row][col]

    def is_empty(self, row: int, col: int) -> bool:
        """Return whether the coordinate is empty and inside the board."""
        return self.in_bounds(row, col) and self.grid[row][col] == EMPTY

    def place(self, row: int, col: int, stone: int) -> bool:
        """Place a stone on an empty point."""
        if stone not in (BLACK, WHITE):
            raise ValueError("stone must be BLACK or WHITE")
        if not self.is_empty(row, col):
            return False
        self.grid[row][col] = stone
        return True

    def remove(self, row: int, col: int) -> int:
        """Remove a stone and return the previous value."""
        if not self.in_bounds(row, col):
            return EMPTY
        stone = self.grid[row][col]
        self.grid[row][col] = EMPTY
        return stone

    def is_full(self) -> bool:
        """Return whether every intersection is occupied."""
        return all(cell != EMPTY for row in self.grid for cell in row)

    def copy(self) -> Board:
        """Return an independent copy of the board."""
        copied = Board(self.size)
        copied.grid = [row[:] for row in self.grid]
        return copied
