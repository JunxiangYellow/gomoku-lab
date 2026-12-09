"""Tests for board state."""

from __future__ import annotations

import unittest

from gomoku import BLACK, EMPTY, WHITE
from gomoku.board import Board


class BoardTest(unittest.TestCase):
    def test_new_board_is_empty(self) -> None:
        board = Board()
        self.assertEqual(board.size, 15)
        self.assertTrue(all(cell == EMPTY for row in board.grid for cell in row))

    def test_place_and_remove(self) -> None:
        board = Board()
        self.assertTrue(board.place(7, 7, BLACK))
        self.assertEqual(board.get(7, 7), BLACK)
        self.assertEqual(board.remove(7, 7), BLACK)
        self.assertTrue(board.is_empty(7, 7))

    def test_place_rejects_occupied_and_out_of_bounds(self) -> None:
        board = Board()
        self.assertTrue(board.place(7, 7, BLACK))
        self.assertFalse(board.place(7, 7, WHITE))
        self.assertFalse(board.place(-1, 0, BLACK))
        self.assertFalse(board.place(15, 0, BLACK))
        self.assertEqual(board.get(7, 7), BLACK)

    def test_place_rejects_invalid_stone(self) -> None:
        board = Board()
        with self.assertRaises(ValueError):
            board.place(0, 0, EMPTY)

    def test_get_out_of_bounds(self) -> None:
        board = Board()
        with self.assertRaises(IndexError):
            board.get(-1, 0)

    def test_is_empty_out_of_bounds(self) -> None:
        board = Board()
        self.assertFalse(board.is_empty(-1, 0))
        self.assertFalse(board.is_empty(15, 0))

    def test_remove_out_of_bounds_and_empty_point(self) -> None:
        board = Board()
        self.assertEqual(board.remove(-1, 0), EMPTY)
        self.assertEqual(board.remove(0, 0), EMPTY)

    def test_is_full(self) -> None:
        board = Board(2)
        self.assertFalse(board.is_full())
        for row in range(2):
            for col in range(2):
                board.place(row, col, BLACK)
        self.assertTrue(board.is_full())
        board.remove(0, 0)
        self.assertFalse(board.is_full())

    def test_copy_is_independent(self) -> None:
        board = Board(3)
        board.place(1, 1, BLACK)
        copied = board.copy()
        copied.place(0, 0, WHITE)
        self.assertEqual(board.get(0, 0), EMPTY)
        self.assertEqual(copied.get(0, 0), WHITE)

    def test_board_size_must_be_positive(self) -> None:
        with self.assertRaises(ValueError):
            Board(0)


if __name__ == "__main__":
    unittest.main()
