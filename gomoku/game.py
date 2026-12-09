"""Game state for Gomoku."""

from __future__ import annotations

from dataclasses import dataclass

from . import BLACK, BOARD_SIZE, WHITE
from .board import Board
from .rules import check_winner, is_draw

MODE_PVP = "pvp"
MODE_PVE = "pve"

PLAYING = "playing"
BLACK_WIN = "black_win"
WHITE_WIN = "white_win"
DRAW = "draw"


@dataclass(frozen=True)
class Move:
    """A single move."""

    row: int
    col: int
    stone: int


@dataclass(frozen=True)
class MoveResult:
    """The outcome of an attempted move."""

    ok: bool
    message: str
    status: str
    winner: int | None = None


class Game:
    """Two-player Gomoku game state."""

    def __init__(self, mode: str = MODE_PVP, size: int = BOARD_SIZE) -> None:
        if mode not in (MODE_PVP, MODE_PVE):
            raise ValueError("mode must be pvp or pve")
        self.mode = mode
        self.size = size
        self.board = Board(size)
        self.history: list[Move] = []
        self.current_player = BLACK
        self.status = PLAYING
        self.winner: int | None = None

    @property
    def last_move(self) -> tuple[int, int] | None:
        """Return the last move coordinate, if any."""
        if not self.history:
            return None
        move = self.history[-1]
        return (move.row, move.col)

    @property
    def is_over(self) -> bool:
        """Return whether the game has ended."""
        return self.status != PLAYING

    def play(self, row: int, col: int) -> MoveResult:
        """Attempt to place the current player's stone."""
        if self.is_over:
            return MoveResult(False, "棋局已结束", self.status, self.winner)

        if not self.board.in_bounds(row, col):
            return MoveResult(False, "坐标超出棋盘", self.status, self.winner)

        if not self.board.is_empty(row, col):
            return MoveResult(False, "该位置已有棋子", self.status, self.winner)

        stone = self.current_player
        self.board.place(row, col, stone)
        self.history.append(Move(row, col, stone))

        winner = check_winner(self.board, (row, col))
        if winner is not None:
            self.winner = winner
            self.status = BLACK_WIN if winner == BLACK else WHITE_WIN
        elif is_draw(self.board, winner):
            self.status = DRAW
        else:
            self.current_player = WHITE if stone == BLACK else BLACK

        return MoveResult(True, "落子成功", self.status, self.winner)

    def undo(self) -> bool:
        """Undo the last move while the game is still running."""
        if self.is_over or not self.history:
            return False

        move = self.history.pop()
        self.board.remove(move.row, move.col)
        self.current_player = move.stone
        return True

    def reset(self) -> None:
        """Clear the board and all game state."""
        self.board = Board(self.size)
        self.history = []
        self.current_player = BLACK
        self.status = PLAYING
        self.winner = None
