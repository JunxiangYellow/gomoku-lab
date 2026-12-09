"""Tests for game state."""

from __future__ import annotations

import unittest

from gomoku import BLACK, EMPTY, WHITE
from gomoku.game import (
    BLACK_WIN,
    DRAW,
    MODE_PVE,
    MODE_PVP,
    PLAYING,
    WHITE_WIN,
    Game,
)


class GameTest(unittest.TestCase):
    def test_initial_state(self) -> None:
        game = Game()
        self.assertEqual(game.mode, MODE_PVP)
        self.assertEqual(game.current_player, BLACK)
        self.assertEqual(game.status, PLAYING)
        self.assertEqual(game.history, [])
        self.assertIsNone(game.last_move)
        self.assertFalse(game.is_over)

    def test_play_alternates_players_and_records_history(self) -> None:
        game = Game()
        first = game.play(7, 7)
        self.assertTrue(first.ok)
        self.assertEqual(game.current_player, WHITE)
        self.assertEqual(game.last_move, (7, 7))

        second = game.play(8, 8)
        self.assertTrue(second.ok)
        self.assertEqual(game.current_player, BLACK)
        self.assertEqual(game.history[-1].stone, WHITE)

    def test_play_rejects_out_of_bounds_and_occupied(self) -> None:
        game = Game()
        self.assertFalse(game.play(-1, 0).ok)
        self.assertFalse(game.play(15, 0).ok)
        self.assertTrue(game.play(7, 7).ok)
        self.assertFalse(game.play(7, 7).ok)

    def test_play_rejects_after_game_over(self) -> None:
        game = Game()
        for col in range(5):
            game.play(14, col)
            if col < 4:
                game.play(13, col)
        self.assertEqual(game.status, BLACK_WIN)
        self.assertTrue(game.is_over)
        result = game.play(12, 0)
        self.assertFalse(result.ok)
        self.assertEqual(result.message, "棋局已结束")

    def test_black_horizontal_win(self) -> None:
        game = Game()
        for col in range(5):
            game.play(14, col)
            if col < 4:
                game.play(13, col)
        self.assertEqual(game.status, BLACK_WIN)
        self.assertEqual(game.winner, BLACK)

    def test_white_vertical_win(self) -> None:
        game = Game()
        game.play(14, 0)
        for row in range(10, 5, -1):
            game.play(row, 7)
            if row > 6:
                game.play(13, 11 - row)
        self.assertEqual(game.status, WHITE_WIN)
        self.assertEqual(game.winner, WHITE)

    def test_draw_on_full_small_board(self) -> None:
        game = Game(size=4)
        for row in range(4):
            for col in range(4):
                self.assertTrue(game.play(row, col).ok)
        self.assertTrue(game.is_over)
        self.assertEqual(game.status, DRAW)
        self.assertIsNone(game.winner)

    def test_undo_restores_previous_player_and_board(self) -> None:
        game = Game()
        game.play(7, 7)
        game.play(8, 8)
        self.assertTrue(game.undo())
        self.assertEqual(game.current_player, WHITE)
        self.assertEqual(game.board.get(8, 8), EMPTY)
        self.assertEqual(game.last_move, (7, 7))

    def test_undo_empty_and_after_game_over(self) -> None:
        game = Game()
        self.assertFalse(game.undo())
        for col in range(5):
            game.play(14, col)
            if col < 4:
                game.play(13, col)
        self.assertFalse(game.undo())

    def test_reset_clears_everything(self) -> None:
        game = Game()
        game.play(7, 7)
        game.reset()
        self.assertEqual(game.status, PLAYING)
        self.assertEqual(game.current_player, BLACK)
        self.assertEqual(game.history, [])
        self.assertIsNone(game.winner)
        self.assertTrue(all(cell == EMPTY for row in game.board.grid for cell in row))

    def test_invalid_mode(self) -> None:
        with self.assertRaises(ValueError):
            Game(mode="invalid")

    def test_pve_mode_is_accepted(self) -> None:
        game = Game(mode=MODE_PVE)
        self.assertEqual(game.mode, MODE_PVE)


if __name__ == "__main__":
    unittest.main()
