"""A testable Gomoku AI with one-ply and Negamax search modes."""

from __future__ import annotations

import random
import time

from . import BLACK, EMPTY, WHITE
from .board import Board
from .rules import DIRECTIONS, check_winner

DIFFICULTIES = ("easy", "medium", "hard")
WIN_SCORE = 1_000_000_000
INF = float("inf")

SEARCH_CONFIG: dict[str, dict[str, int | float]] = {
    "easy": {"depth": 0, "candidate_limit": 0, "time_budget": 0.0, "max_nodes": 0},
    "medium": {"depth": 2, "candidate_limit": 12, "time_budget": 0.3, "max_nodes": 2000},
    "hard": {"depth": 3, "candidate_limit": 10, "time_budget": 0.6, "max_nodes": 4000},
}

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
    """Level 1 scoring plus optional Level 2 Negamax search."""

    def __init__(
        self,
        stone: int,
        difficulty: str = "medium",
        rng: random.Random | int | None = None,
        *,
        depth: int | None = None,
        candidate_limit: int | None = None,
        time_budget: float | None = None,
        max_nodes: int | None = None,
    ) -> None:
        if stone not in (BLACK, WHITE):
            raise ValueError("stone must be BLACK or WHITE")
        if difficulty not in DIFFICULTIES:
            raise ValueError("difficulty must be easy, medium or hard")
        self.stone = stone
        self.difficulty = difficulty
        config = SEARCH_CONFIG[difficulty]
        self.depth = int(config["depth"]) if depth is None else depth
        self.candidate_limit = (
            int(config["candidate_limit"]) if candidate_limit is None else candidate_limit
        )
        self.time_budget = float(config["time_budget"]) if time_budget is None else time_budget
        self.max_nodes = int(config["max_nodes"]) if max_nodes is None else max_nodes
        self.child_limit = max(4, self.candidate_limit // 2) if self.candidate_limit else 8

        if isinstance(rng, random.Random):
            self.rng = rng
        elif rng is None:
            self.rng = random.Random()
        else:
            self.rng = random.Random(rng)

        self._deadline: float | None = None
        self._nodes = 0
        self._timed_out = False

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

        scored = [
            (self._score_for(board, row, col, self.stone), row, col) for row, col in candidates
        ]
        scored.sort(key=lambda item: (-item[0], item[1], item[2]))
        if self.depth <= 0:
            return self._pick(scored)
        return self._search(board, scored)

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

    def _score_for(self, board: Board, row: int, col: int, stone: int) -> float:
        opponent = WHITE if stone == BLACK else BLACK
        attack = self._pattern_score_after(board, row, col, stone)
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
        limit = max(1, int(len(scored) * 0.3))
        choices = [(row, col) for _, row, col in scored[:limit]]
        row, col = self.rng.choice(choices)
        return (row, col)

    def _search(self, board: Board, scored: list[tuple[float, int, int]]) -> tuple[int, int]:
        ordered = scored[: self.candidate_limit] if self.candidate_limit > 0 else scored
        fallback = (ordered[0][1], ordered[0][2])
        best_move = fallback
        best_score = -INF
        alpha = -INF
        opponent = WHITE if self.stone == BLACK else BLACK
        self._start_clock()

        for _, row, col in ordered:
            if self._budget_exhausted():
                break
            simulated = board.copy()
            simulated.place(row, col, self.stone)
            value = -self._negamax(
                simulated,
                self.depth - 1,
                -INF,
                -alpha,
                opponent,
                (row, col),
                1,
            )
            if self._timed_out:
                break
            if value > best_score:
                best_score = value
                best_move = (row, col)
            if value > alpha:
                alpha = value

        return best_move

    def _negamax(
        self,
        board: Board,
        depth: int,
        alpha: float,
        beta: float,
        player: int,
        last_move: tuple[int, int] | None,
        ply: int,
    ) -> float:
        self._nodes += 1
        if self._budget_exhausted():
            return 0

        if last_move is not None:
            winner = check_winner(board, last_move)
            if winner is not None:
                return -WIN_SCORE + ply

        if depth <= 0:
            return self._evaluate(board, player)

        candidates = self._ordered_candidates(board, player, self.child_limit)
        if not candidates:
            return 0

        for row, col in candidates:
            simulated = board.copy()
            simulated.place(row, col, player)
            if check_winner(simulated, (row, col)) == player:
                value = WIN_SCORE - (ply + 1)
            else:
                value = -self._negamax(
                    simulated,
                    depth - 1,
                    -beta,
                    -alpha,
                    WHITE if player == BLACK else BLACK,
                    (row, col),
                    ply + 1,
                )
            if self._timed_out:
                return alpha
            if value > alpha:
                alpha = value
            if alpha >= beta:
                break

        return alpha

    def _ordered_candidates(self, board: Board, stone: int, limit: int) -> list[tuple[int, int]]:
        scored = [
            (self._score_for(board, row, col, stone), row, col)
            for row, col in self._candidates(board)
        ]
        scored.sort(key=lambda item: (-item[0], item[1], item[2]))
        return [(row, col) for _, row, col in scored[:limit]]

    def _evaluate(self, board: Board, stone: int) -> float:
        opponent = WHITE if stone == BLACK else BLACK
        own = self._pattern_total(board, stone)
        other = self._pattern_total(board, opponent)
        center = self._center_bonus(board, stone)
        return own - other * 1.1 + center

    def _pattern_total(self, board: Board, stone: int) -> float:
        total = 0
        for row in range(board.size):
            for col in range(board.size):
                if board.get(row, col) != stone:
                    continue
                for dr, dc in DIRECTIONS:
                    total += _line_value(board, row, col, dr, dc, stone)
        return total

    def _center_bonus(self, board: Board, stone: int) -> float:
        center = board.size // 2
        total = 0
        for row in range(board.size):
            for col in range(board.size):
                if board.get(row, col) != stone:
                    continue
                distance = abs(row - center) + abs(col - center)
                total += max(0, 3 - distance) * 2
        return total

    def _start_clock(self) -> None:
        self._nodes = 0
        self._timed_out = False
        if self.time_budget > 0:
            self._deadline = time.monotonic() + self.time_budget
        else:
            self._deadline = time.monotonic()

    def _budget_exhausted(self) -> bool:
        if self._deadline is not None and time.monotonic() >= self._deadline:
            self._timed_out = True
        if self.max_nodes > 0 and self._nodes >= self.max_nodes:
            self._timed_out = True
        return self._timed_out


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
