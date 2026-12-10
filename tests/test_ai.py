"""Tests for the Level 1 and Level 2 AI."""

from __future__ import annotations

import random
import unittest
from unittest.mock import patch

from gomoku import BLACK, WHITE
from gomoku.ai import AI, WIN_SCORE
from gomoku.board import Board


def board_with(moves: list[tuple[int, int, int]]) -> Board:
    board = Board()
    for row, col, stone in moves:
        if not board.place(row, col, stone):
            raise AssertionError(f"could not place at ({row}, {col})")
    return board


class AITest(unittest.TestCase):
    def test_empty_board_chooses_center(self) -> None:
        board = Board()
        for difficulty in ("easy", "medium", "hard"):
            ai = AI(BLACK, difficulty, rng=7)
            self.assertEqual(ai.choose_move(board), (7, 7))

    def test_immediate_win(self) -> None:
        board = board_with([(7, 6, WHITE)] + [(7, col, BLACK) for col in range(7, 11)])
        ai = AI(BLACK, "hard", rng=7)
        self.assertEqual(ai.choose_move(board), (7, 11))

    def test_blocks_only_winning_endpoint(self) -> None:
        board = board_with([(7, 6, BLACK)] + [(7, col, WHITE) for col in range(7, 11)])
        ai = AI(BLACK, "hard", rng=7)
        self.assertEqual(ai.choose_move(board), (7, 11))

    def test_candidate_is_near_existing_stone(self) -> None:
        board = board_with([(7, 7, BLACK)])
        ai = AI(WHITE, "medium", rng=7)
        row, col = ai.choose_move(board)
        self.assertLessEqual(abs(row - 7), 2)
        self.assertLessEqual(abs(col - 7), 2)
        self.assertTrue(board.is_empty(row, col))

    def test_all_difficulties_return_legal_moves(self) -> None:
        board = board_with([(7, 7, BLACK), (8, 8, WHITE)])
        for difficulty in ("easy", "medium", "hard"):
            ai = AI(BLACK, difficulty, rng=11)
            move = ai.choose_move(board)
            self.assertIsNotNone(move)
            row, col = move
            self.assertTrue(board.in_bounds(row, col))
            self.assertTrue(board.is_empty(row, col))

    def test_same_seed_is_deterministic(self) -> None:
        board = board_with([(7, 7, BLACK)])
        first = AI(WHITE, "medium", rng=42).choose_move(board)
        second = AI(WHITE, "medium", rng=42).choose_move(board)
        self.assertEqual(first, second)

    def test_accepts_random_instance_and_none_seed(self) -> None:
        board = board_with([(7, 7, BLACK)])
        self.assertTrue(AI(WHITE, "easy", rng=random.Random(3)).choose_move(board))
        self.assertTrue(AI(WHITE, "easy").choose_move(board))

    def test_does_not_modify_board(self) -> None:
        board = board_with([(7, 7, BLACK)])
        before = [row[:] for row in board.grid]
        AI(WHITE, "hard", rng=5).choose_move(board)
        self.assertEqual(before, board.grid)

    def test_private_helpers_reject_occupied_point(self) -> None:
        board = board_with([(7, 7, BLACK)])
        ai = AI(WHITE, "hard", rng=5)
        self.assertFalse(ai._would_win(board, 7, 7, WHITE))
        self.assertEqual(ai._pattern_score_after(board, 7, 7, WHITE), 0)

    def test_full_board_returns_none(self) -> None:
        board = Board(4)
        for row in range(4):
            for col in range(4):
                board.place(row, col, BLACK)
        self.assertIsNone(AI(BLACK, "hard", rng=1).choose_move(board))

    def test_invalid_stone_and_difficulty(self) -> None:
        with self.assertRaises(ValueError):
            AI(0)
        with self.assertRaises(ValueError):
            AI(BLACK, "impossible")

    def test_search_config_by_difficulty(self) -> None:
        self.assertEqual(AI(BLACK, "easy").depth, 0)
        self.assertEqual(AI(BLACK, "medium").depth, 2)
        self.assertEqual(AI(BLACK, "hard").depth, 3)

    def test_medium_and_hard_find_two_step_threat(self) -> None:
        board = board_with(
            [(7, 7, BLACK), (7, 8, BLACK), (7, 9, BLACK), (5, 5, WHITE), (5, 6, WHITE)]
        )
        for difficulty in ("medium", "hard"):
            move = AI(BLACK, difficulty, rng=7).choose_move(board)
            self.assertIn(move, {(7, 6), (7, 10)})

    def test_time_budget_zero_still_returns_legal_move(self) -> None:
        board = board_with([(7, 7, BLACK)])
        ai = AI(WHITE, "hard", rng=7, time_budget=0.0)
        move = ai.choose_move(board)
        self.assertIsNotNone(move)
        self.assertTrue(board.is_empty(*move))

    def test_node_budget_still_returns_legal_move(self) -> None:
        board = board_with([(7, 7, BLACK)])
        ai = AI(WHITE, "medium", rng=7, max_nodes=1)
        move = ai.choose_move(board)
        self.assertIsNotNone(move)
        self.assertTrue(board.is_empty(*move))

    def test_root_search_checks_budget_before_first_move(self) -> None:
        board = board_with([(7, 7, BLACK)])
        ai = AI(WHITE, "medium", rng=7, time_budget=0.0)
        scored = [(0.0, 7, 8), (0.0, 6, 8)]
        self.assertEqual(ai._search(board, scored), (7, 8))

    def test_root_search_breaks_after_negamax_timeout(self) -> None:
        board = board_with([(7, 7, BLACK)])
        ai = AI(WHITE, "medium", rng=7, time_budget=0.1)
        scored = [(0.0, 7, 8), (0.0, 6, 8)]
        with patch("gomoku.ai.time.monotonic", side_effect=[0.0, 0.0, 1.0]):
            ai._search(board, scored)
        self.assertTrue(ai._timed_out)

    def test_negamax_terminal_and_no_candidates(self) -> None:
        board = board_with([(7, col, BLACK) for col in range(7, 12)])
        ai = AI(WHITE, "medium", rng=7)
        self.assertEqual(
            ai._negamax(board, 1, -float("inf"), float("inf"), WHITE, (7, 11), 1),
            -WIN_SCORE + 1,
        )
        full = Board(4)
        for row in range(4):
            for col in range(4):
                full.place(row, col, BLACK)
        self.assertEqual(ai._negamax(full, 1, -float("inf"), float("inf"), BLACK, None, 0), 0)

    def test_negamax_finds_winning_move(self) -> None:
        board = board_with([(7, 6, WHITE)] + [(7, col, BLACK) for col in range(7, 11)])
        ai = AI(BLACK, "medium", rng=7)
        score = ai._negamax(board, 1, -float("inf"), float("inf"), BLACK, None, 0)
        self.assertGreaterEqual(score, WIN_SCORE - 1)

    def test_negamax_returns_zero_when_budget_exhausted(self) -> None:
        board = board_with([(7, 7, BLACK)])
        ai = AI(WHITE, "medium", rng=7)
        ai._deadline = 0.0
        self.assertEqual(ai._negamax(board, 1, -float("inf"), float("inf"), WHITE, None, 0), 0)
        self.assertTrue(ai._timed_out)

    def test_negamax_returns_alpha_after_child_timeout(self) -> None:
        board = board_with([(7, 7, BLACK)])
        ai = AI(WHITE, "medium", rng=7, time_budget=0.1)
        with patch("gomoku.ai.time.monotonic", side_effect=[0.0, 0.0, 1.0]):
            ai._start_clock()
            ai._negamax(board, 2, -float("inf"), float("inf"), WHITE, None, 0)
        self.assertTrue(ai._timed_out)

    def test_clock_and_budget_flags(self) -> None:
        ai = AI(WHITE, "medium", rng=7, time_budget=0.0)
        ai._start_clock()
        self.assertIsNotNone(ai._deadline)
        ai._deadline = 0.0
        self.assertTrue(ai._budget_exhausted())
        ai._deadline = None
        ai.max_nodes = 1
        ai._nodes = 1
        self.assertTrue(ai._budget_exhausted())


if __name__ == "__main__":
    unittest.main()
