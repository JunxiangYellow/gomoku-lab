"""Tests for the command-line interface."""

from __future__ import annotations

import unittest

from gomoku import BLACK, WHITE
from gomoku.ai import AI
from gomoku.board import Board
from gomoku.cli import (
    format_coordinate,
    main,
    parse_coordinate,
    render_board,
    result_text,
    run_game,
    select_difficulty,
    select_mode,
    status_text,
)
from gomoku.game import BLACK_WIN, DRAW, MODE_PVE, MODE_PVP, WHITE_WIN, Game


def scripted_input(values: list[str]):
    iterator = iter(values)

    def input_fn(prompt: str) -> str:
        try:
            return next(iterator)
        except StopIteration as exc:
            raise EOFError from exc

    return input_fn


class CoordinateTest(unittest.TestCase):
    def test_format_coordinate(self) -> None:
        self.assertEqual(format_coordinate(7, 7), "H8")
        self.assertEqual(format_coordinate(14, 0), "A1")
        self.assertEqual(format_coordinate(0, 14), "O15")

    def test_format_coordinate_out_of_bounds(self) -> None:
        with self.assertRaises(ValueError):
            format_coordinate(-1, 0)

    def test_parse_coordinate(self) -> None:
        self.assertEqual(parse_coordinate("H8"), (7, 7))
        self.assertEqual(parse_coordinate(" h8 "), (7, 7))
        self.assertEqual(parse_coordinate("A1"), (14, 0))
        self.assertEqual(parse_coordinate("O15"), (0, 14))

    def test_parse_coordinate_rejects_bad_input(self) -> None:
        for text in ["", "H", "8", "HX", "H0", "H16", "P8", "你8"]:
            self.assertIsNone(parse_coordinate(text), text)

    def test_parse_coordinate_uses_board_size(self) -> None:
        self.assertEqual(parse_coordinate("D4", 4), (0, 3))
        self.assertIsNone(parse_coordinate("E4", 4))


class RenderTest(unittest.TestCase):
    def test_empty_board_has_header_and_rows(self) -> None:
        rendered = render_board(Board())
        self.assertIn("A B C D E F G H I J K L M N O", rendered)
        self.assertIn("15", rendered)
        self.assertIn(" 1  . . .", rendered)
        self.assertEqual(rendered.count("."), 225)

    def test_last_move_markers(self) -> None:
        board = Board()
        board.place(7, 7, BLACK)
        board.place(8, 8, WHITE)
        self.assertIn("x", render_board(board, (7, 7)))
        self.assertIn("o", render_board(board, (8, 8)))
        self.assertIn("X", render_board(board, (8, 8)))
        self.assertIn("O", render_board(board, (7, 7)))

    def test_status_and_result(self) -> None:
        game = Game()
        self.assertIn("模式: 双人", status_text(game))
        self.assertIn("最后一手: -", status_text(game))
        game.play(7, 7)
        self.assertIn("最后一手: H8", status_text(game))
        self.assertEqual(result_text(game), "")

        game.status = BLACK_WIN
        self.assertEqual(result_text(game), "黑棋获胜")
        game.status = WHITE_WIN
        self.assertEqual(result_text(game), "白棋获胜")
        game.status = DRAW
        self.assertEqual(result_text(game), "平局")
        game.mode = MODE_PVE
        self.assertIn("模式: 人机", status_text(game))


class ModeTest(unittest.TestCase):
    def test_select_pvp(self) -> None:
        output: list[str] = []
        mode = select_mode(scripted_input(["1"]), output.append)
        self.assertEqual(mode, MODE_PVP)
        self.assertIn("1. 双人对战", output)

    def test_select_pve(self) -> None:
        output: list[str] = []
        mode = select_mode(scripted_input(["2"]), output.append)
        self.assertEqual(mode, MODE_PVE)
        self.assertIn("2. 人机对战", output)

    def test_select_retries_then_eof(self) -> None:
        output: list[str] = []
        self.assertIsNone(select_mode(scripted_input(["x"]), output.append))
        self.assertIn("错误: 请输入 1 或 2", output)


class DifficultyTest(unittest.TestCase):
    def test_difficulty_choices(self) -> None:
        for answer, expected in [("1", "easy"), ("2", "medium"), ("", "medium"), ("3", "hard")]:
            output: list[str] = []
            self.assertEqual(select_difficulty(scripted_input([answer]), output.append), expected)

    def test_difficulty_retries_then_eof(self) -> None:
        output: list[str] = []
        self.assertIsNone(select_difficulty(scripted_input(["x"]), output.append))
        self.assertIn("错误: 请输入 1、2 或 3", output)


class GameLoopTest(unittest.TestCase):
    def test_quit_immediately(self) -> None:
        output: list[str] = []
        self.assertEqual(run_game(Game(), scripted_input(["quit"]), output.append), 0)
        self.assertIn("输入 help 查看命令。", output)

    def test_help_undo_restart_and_errors(self) -> None:
        output: list[str] = []
        inputs = ["", "help", "H8", "H8", "undo", "undo", "restart", "quit"]
        self.assertEqual(run_game(Game(), scripted_input(inputs), output.append), 0)
        text = "\n".join(output)
        self.assertIn("命令:", text)
        self.assertIn("已悔棋", text)
        self.assertIn("错误: 没有可悔的棋", text)
        self.assertIn("已重开", text)
        self.assertIn("错误: 该位置已有棋子", text)

    def test_invalid_coordinate(self) -> None:
        output: list[str] = []
        self.assertEqual(run_game(Game(), scripted_input(["Z9", "quit"]), output.append), 0)
        self.assertIn("错误: 坐标无效", "\n".join(output))

    def test_eof_during_play(self) -> None:
        output: list[str] = []
        self.assertEqual(run_game(Game(), scripted_input([]), output.append), 0)

    def test_game_over_then_restart_and_quit(self) -> None:
        game = Game()
        inputs = [
            "H8",
            "A1",
            "I8",
            "B1",
            "J8",
            "C1",
            "K8",
            "D1",
            "L8",
            "bad",
            "restart",
            "quit",
        ]
        output: list[str] = []
        self.assertEqual(run_game(game, scripted_input(inputs), output.append), 0)
        text = "\n".join(output)
        self.assertIn("黑棋获胜", text)
        self.assertIn("错误: 棋局已结束", text)
        self.assertIn("已重开", text)

    def test_game_over_then_eof(self) -> None:
        game = Game()
        for col in range(5):
            game.play(14, col)
            if col < 4:
                game.play(13, col)
        output: list[str] = []
        self.assertEqual(run_game(game, scripted_input([]), output.append), 0)

    def test_game_over_then_quit(self) -> None:
        game = Game()
        for col in range(5):
            game.play(14, col)
            if col < 4:
                game.play(13, col)
        output: list[str] = []
        self.assertEqual(run_game(game, scripted_input(["quit"]), output.append), 0)
        self.assertIn("黑棋获胜", "\n".join(output))

    def test_pve_ai_moves_after_human(self) -> None:
        game = Game(MODE_PVE)
        ai = AI(WHITE, "hard", rng=1)
        output: list[str] = []
        self.assertEqual(run_game(game, scripted_input(["H8", "quit"]), output.append, ai), 0)
        self.assertEqual(len(game.history), 2)
        self.assertIn("AI 落子", "\n".join(output))

    def test_pve_undo_removes_human_and_ai_pair(self) -> None:
        game = Game(MODE_PVE)
        ai = AI(WHITE, "hard", rng=1)
        output: list[str] = []
        self.assertEqual(
            run_game(game, scripted_input(["H8", "undo", "quit"]), output.append, ai), 0
        )
        self.assertEqual(game.history, [])
        self.assertEqual(game.current_player, BLACK)
        self.assertIn("已悔棋", "\n".join(output))

    def test_pve_default_ai(self) -> None:
        game = Game(MODE_PVE)
        output: list[str] = []
        self.assertEqual(run_game(game, scripted_input(["H8", "quit"]), output.append), 0)
        self.assertEqual(len(game.history), 2)

    def test_main_pvp_and_quit(self) -> None:
        output: list[str] = []
        self.assertEqual(main(scripted_input(["1", "quit"]), output.append), 0)
        self.assertIn("Gomoku Lab", output)

    def test_main_pve_and_cancel_difficulty(self) -> None:
        output: list[str] = []
        self.assertEqual(main(scripted_input(["2"]), output.append), 0)
        self.assertIn("1. 简单", output)

    def test_main_pve_with_difficulty(self) -> None:
        output: list[str] = []
        self.assertEqual(main(scripted_input(["2", "3", "quit"]), output.append), 0)
        self.assertIn("3. 困难", output)

    def test_pve_ai_returns_no_move(self) -> None:
        game = Game(MODE_PVE)

        class NullAI:
            def choose_move(self, board):
                return None

        output: list[str] = []
        self.assertEqual(run_game(game, scripted_input(["H8", "quit"]), output.append, NullAI()), 0)
        self.assertIn("AI 没有合法落点", "\n".join(output))

    def test_pve_ai_returns_occupied_point(self) -> None:
        game = Game(MODE_PVE)

        class BadAI:
            def choose_move(self, board):
                return (7, 7)

        output: list[str] = []
        self.assertEqual(run_game(game, scripted_input(["H8", "quit"]), output.append, BadAI()), 0)
        self.assertIn("AI 落子失败", "\n".join(output))

    def test_main_eof(self) -> None:
        output: list[str] = []
        self.assertEqual(main(scripted_input([]), output.append), 0)


if __name__ == "__main__":
    unittest.main()
