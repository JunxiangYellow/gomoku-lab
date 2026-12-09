"""Win and draw rules for Gomoku."""

from __future__ import annotations

from . import EMPTY, WIN_LENGTH
from .board import Board

DIRECTIONS = ((0, 1), (1, 0), (1, 1), (1, -1))


def count_in_direction(board: Board, row: int, col: int, dr: int, dc: int, stone: int) -> int:
    """Count consecutive stones in one direction, excluding the origin."""
    count = 0
    current_row = row + dr
    current_col = col + dc
    while (
        board.in_bounds(current_row, current_col) and board.get(current_row, current_col) == stone
    ):
        count += 1
        current_row += dr
        current_col += dc
    return count


def check_winner(board: Board, last_move: tuple[int, int] | None) -> int | None:
    """Return the winning stone, or ``None`` if the last move did not win."""
    if last_move is None:
        return None

    row, col = last_move
    if not board.in_bounds(row, col):
        return None

    stone = board.get(row, col)
    if stone == EMPTY:
        return None

    for dr, dc in DIRECTIONS:
        total = 1
        total += count_in_direction(board, row, col, dr, dc, stone)
        total += count_in_direction(board, row, col, -dr, -dc, stone)
        if total >= WIN_LENGTH:
            return stone

    return None


def is_draw(board: Board, winner: int | None = None) -> bool:
    """Return whether the board is full and nobody has won."""
    return board.is_full() and winner is None
