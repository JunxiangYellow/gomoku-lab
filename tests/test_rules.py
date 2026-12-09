"""Tests for win and draw rules."""

from __future__ import annotations

import unittest

from gomoku import BLACK, EMPTY, WHITE
from gomoku.board import Board
from gomoku.rules import check_winner, count_in_direction, is_draw


def board_from_moves(moves: list[tuple[int, int, int]]) -> Board:
    """Build a board from ``(column, row, stone)`` coordinates."""
    board = Board()
    for column, row, stone in moves:
        placed = board.place(15 - row, column, stone)
        if not placed:
            raise AssertionError(f"could not place at column={column}, row={row}")
    return board


def line(column: int, row: int, count: int, stone: int) -> list[tuple[int, int, int]]:
    """Build a horizontal line."""
    return [(column + offset, row, stone) for offset in range(count)]


class RulesTest(unittest.TestCase):
    def test_horizontal_win(self) -> None:
        board = board_from_moves(line(7, 8, 5, BLACK))
        self.assertEqual(check_winner(board, (7, 11)), BLACK)

    def test_vertical_win(self) -> None:
        board = board_from_moves([(7, row, BLACK) for row in range(8, 13)])
        self.assertEqual(check_winner(board, (3, 7)), BLACK)

    def test_main_diagonal_win(self) -> None:
        board = board_from_moves([(7 + offset, 8 + offset, BLACK) for offset in range(5)])
        self.assertEqual(check_winner(board, (3, 11)), BLACK)

    def test_anti_diagonal_win(self) -> None:
        board = board_from_moves([(7 + offset, 8 - offset, BLACK) for offset in range(5)])
        self.assertEqual(check_winner(board, (11, 11)), BLACK)

    def test_edge_win(self) -> None:
        board = board_from_moves(line(0, 1, 5, BLACK))
        self.assertEqual(check_winner(board, (14, 4)), BLACK)

    def test_overline_wins_in_freestyle(self) -> None:
        board = board_from_moves(line(0, 1, 6, BLACK))
        self.assertEqual(check_winner(board, (14, 5)), BLACK)

    def test_four_is_not_a_win(self) -> None:
        board = board_from_moves(line(0, 1, 4, BLACK))
        self.assertIsNone(check_winner(board, (14, 3)))

    def test_blocked_four_is_not_a_win(self) -> None:
        moves = line(0, 1, 4, BLACK) + [(4, 1, WHITE)]
        board = board_from_moves(moves)
        self.assertIsNone(check_winner(board, (14, 3)))

    def test_gap_is_not_a_win(self) -> None:
        moves = line(0, 1, 3, BLACK) + [(4, 1, BLACK), (5, 1, BLACK)]
        board = board_from_moves(moves)
        self.assertIsNone(check_winner(board, (14, 5)))

    def test_last_move_in_middle_counts_both_directions(self) -> None:
        board = board_from_moves(line(0, 1, 5, BLACK))
        self.assertEqual(check_winner(board, (14, 2)), BLACK)

    def test_no_last_move(self) -> None:
        self.assertIsNone(check_winner(Board(), None))

    def test_last_move_out_of_bounds(self) -> None:
        self.assertIsNone(check_winner(Board(), (15, 0)))

    def test_last_move_on_empty_point(self) -> None:
        self.assertIsNone(check_winner(Board(), (0, 0)))

    def test_count_in_direction(self) -> None:
        board = board_from_moves(line(0, 1, 4, BLACK))
        self.assertEqual(count_in_direction(board, 14, 0, 0, 1, BLACK), 3)
        self.assertEqual(count_in_direction(board, 14, 3, 0, 1, BLACK), 0)

    def test_draw_on_full_small_board(self) -> None:
        board = Board(4)
        for row in range(4):
            for col in range(4):
                board.place(row, col, BLACK)
        self.assertIsNone(check_winner(board, (3, 3)))
        self.assertTrue(is_draw(board))

    def test_not_draw_when_board_not_full(self) -> None:
        self.assertFalse(is_draw(Board(), None))

    def test_not_draw_when_winner_exists(self) -> None:
        board = Board(5)
        for col in range(5):
            board.place(0, col, BLACK)
        for row in range(4, 5):
            for col in range(5):
                board.place(row, col, WHITE)
        self.assertFalse(is_draw(board, BLACK))

    def test_empty_board_has_no_win(self) -> None:
        self.assertIsNone(check_winner(Board(), None))
        self.assertEqual(EMPTY, 0)


if __name__ == "__main__":
    unittest.main()
