"""A small, testable Gomoku AI (Level 1)."""

from __future__ import annotations

import random

from . import BLACK, EMPTY, WHITE
from .board import Board
from .rules import DIRECTIONS, check_winner

DIFFICULTIES = ("easy", "medium", "hard")

PATTERN_SCORES: dict[tuple[int, int], int] = {
    (5, 0): 1_000_000,
    (5, 1): 1_000_000,
    (5, 2): 1_000_000,
    (4, 2): 100_000,
    (4, 1): 10_000,
    (4, 0): 1_000,
    (3, 2): 8_000,
    (3, 1): 800,
    (3, 0): 0,
    (2, 2): 500,
    (2, 1): 100,
    (2, 0): 0,
    (1, 2): 10,
    (1, 1): 1,
    (1, 0): 0,
}


class AI:
    """A one-ply AI with immediate win, block and simple pattern scoring."""

    def __init__(
        self,
        stone: int,
        difficulty: str = "medium",
        rng: random.Random | int | None = None,
    ) -> None:
        if stone not in (BLACK, WHITE):
            raise ValueError("stone must be BLACK or WHITE")
        if difficulty not in DIFFICULTIES:
            raise ValueError("difficulty must be easy, medium or hard")
        self.stone = stone
        self.difficulty = difficulty
        if isinstance(rng, random.Random):
            self.rng = rng
        elif rng is None:
            self.rng = random.Random()
        else:
            self.rng = random.Random(rng)

    def choose_move(self, board: Board) -> tuple[int, int] | None:
        """Choose a legal move without modifying the input board."""
        candidates = self._candidates(board)
        if not candidates:
            return None

        for row, col in candidates:
            if self._would_win(board, row, col, self.stone):
                return (row, col)

        opponent = WHITE if self.stone == BLACK else BLACK
        for row, col in candidates:
            if self._would_win(board, row, col, opponent):
                return (row, col)

        scored = [(self._score_move(board, row, col), row, col) for row, col in candidates]
        scored.sort(key=lambda item: (-item[0], item[1], item[2]))
        return self._pick(scored)

    def _candidates(self, board: Board) -> list[tuple[int, int]]:
        stones = [
            (row, col)
            for row in range(board.size)
            for col in range(board.size)
            if board.get(row, col) != EMPTY
        ]
        if not stones:
            center = board.size // 2
            return [(center, center)]

        candidates: set[tuple[int, int]] = set()
        for row, col in stones:
            for dr in range(-2, 3):
                for dc in range(-2, 3):
                    target_row = row + dr
                    target_col = col + dc
                    if board.is_empty(target_row, target_col):
                        candidates.add((target_row, target_col))

        if candidates:
            return sorted(candidates)
        return [
            (row, col)
            for row in range(board.size)
            for col in range(board.size)
            if board.is_empty(row, col)
        ]

    def _would_win(self, board: Board, row: int, col: int, stone: int) -> bool:
        simulated = board.copy()
        if not simulated.place(row, col, stone):
            return False
        return check_winner(simulated, (row, col)) == stone

    def _score_move(self, board: Board, row: int, col: int) -> float:
        attack = self._pattern_score_after(board, row, col, self.stone)
        opponent = WHITE if self.stone == BLACK else BLACK
        defense = self._pattern_score_after(board, row, col, opponent)
        return attack + defense * 1.1

    def _pattern_score_after(self, board: Board, row: int, col: int, stone: int) -> float:
        simulated = board.copy()
        if not simulated.place(row, col, stone):
            return 0
        total = 0
        for dr, dc in DIRECTIONS:
            total += _line_value(simulated, row, col, dr, dc, stone)
        return total

    def _pick(self, scored: list[tuple[float, int, int]]) -> tuple[int, int]:
        if self.difficulty == "hard":
            best = scored[0][0]
            choices = [(row, col) for score, row, col in scored if score == best]
        elif self.difficulty == "medium":
            choices = [(row, col) for _, row, col in scored[:5]]
        else:
            limit = max(1, int(len(scored) * 0.3))
            choices = [(row, col) for _, row, col in scored[:limit]]
        row, col = self.rng.choice(choices)
        return (row, col)


def _line_value(board: Board, row: int, col: int, dr: int, dc: int, stone: int) -> int:
    count = 1
    open_ends = 0
    for direction in (1, -1):
        current_row = row + dr * direction
        current_col = col + dc * direction
        while (
            board.in_bounds(current_row, current_col)
            and board.get(current_row, current_col) == stone
        ):
            count += 1
            current_row += dr * direction
            current_col += dc * direction
        if (
            board.in_bounds(current_row, current_col)
            and board.get(current_row, current_col) == EMPTY
        ):
            open_ends += 1
    return PATTERN_SCORES.get((min(count, 5), open_ends), 0)
