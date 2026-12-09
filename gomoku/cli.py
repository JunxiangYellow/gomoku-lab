"""Interactive command-line interface for Gomoku."""

from __future__ import annotations

from collections.abc import Callable

from . import BLACK, BOARD_SIZE, EMPTY, WHITE
from .ai import AI
from .board import Board
from .game import (
    BLACK_WIN,
    DRAW,
    MODE_PVE,
    MODE_PVP,
    PLAYING,
    WHITE_WIN,
    Game,
)

InputFn = Callable[[str], str]
OutputFn = Callable[[str], None]

HELP_TEXT = """命令:
  H8        在 H8 落子（不区分大小写，前后空格忽略）
  undo      悔棋
  restart   重开
  quit      退出
  help      显示帮助"""


def format_coordinate(row: int, col: int, size: int = BOARD_SIZE) -> str:
    """Convert an internal coordinate to a board label such as ``H8``."""
    if not 0 <= row < size or not 0 <= col < size:
        raise ValueError("coordinate out of bounds")
    return f"{chr(ord('A') + col)}{size - row}"


def parse_coordinate(text: str, size: int = BOARD_SIZE) -> tuple[int, int] | None:
    """Parse a board label into an internal coordinate, or return ``None``."""
    text = text.strip().upper()
    if len(text) < 2:
        return None

    column_letter = text[0]
    row_text = text[1:]
    if not column_letter.isascii() or not column_letter.isalpha():
        return None
    if not row_text.isdigit():
        return None

    column = ord(column_letter) - ord("A")
    row_number = int(row_text)
    if not 0 <= column < size or not 1 <= row_number <= size:
        return None
    return (size - row_number, column)


def render_board(board: Board, last_move: tuple[int, int] | None = None) -> str:
    """Render the board with coordinates and an optional last-move marker."""
    size = board.size
    header = "    " + " ".join(chr(ord("A") + col) for col in range(size))
    lines = [header]
    for row in range(size - 1, -1, -1):
        cells = []
        for col in range(size):
            stone = board.get(row, col)
            if stone == EMPTY:
                cells.append(".")
            elif last_move == (row, col):
                cells.append("x" if stone == BLACK else "o")
            else:
                cells.append("X" if stone == BLACK else "O")
        lines.append(f"{row + 1:>2}  " + " ".join(cells))
    return "\n".join(lines)


def status_text(game: Game) -> str:
    """Return the one-line status shown below the board."""
    mode = "双人" if game.mode == MODE_PVP else "人机"
    current = "黑棋" if game.current_player == BLACK else "白棋"
    if game.last_move is None:
        last = "-"
    else:
        row, col = game.last_move
        last = format_coordinate(row, col, game.size)
    return f"模式: {mode} | 当前: {current} | 最后一手: {last}"


def result_text(game: Game) -> str:
    """Return the final result text, or an empty string while playing."""
    if game.status == BLACK_WIN:
        return "黑棋获胜"
    if game.status == WHITE_WIN:
        return "白棋获胜"
    if game.status == DRAW:
        return "平局"
    return ""


def _ask(input_fn: InputFn, prompt: str) -> str | None:
    try:
        return input_fn(prompt)
    except EOFError:
        return None


def select_mode(input_fn: InputFn = input, output_fn: OutputFn = print) -> str | None:
    """Ask for the game mode; return ``None`` when the user cancels."""
    output_fn("1. 双人对战")
    output_fn("2. 人机对战")
    while True:
        answer = _ask(input_fn, "请选择 [1/2]: ")
        if answer is None:
            return None
        choice = answer.strip()
        if choice == "1":
            return MODE_PVP
        if choice == "2":
            return MODE_PVE
        output_fn("错误: 请输入 1 或 2")


def select_difficulty(input_fn: InputFn = input, output_fn: OutputFn = print) -> str | None:
    """Ask for AI difficulty; empty input selects medium."""
    output_fn("1. 简单")
    output_fn("2. 中等")
    output_fn("3. 困难")
    while True:
        answer = _ask(input_fn, "请选择 [1/2/3]: ")
        if answer is None:
            return None
        choice = answer.strip() or "2"
        if choice == "1":
            return "easy"
        if choice == "2":
            return "medium"
        if choice == "3":
            return "hard"
        output_fn("错误: 请输入 1、2 或 3")


def _undo_last(game: Game) -> bool:
    """Undo one human/AI pair in PvE mode, or one move in PvP mode."""
    if not game.undo():
        return False
    if game.mode == MODE_PVE and game.history and game.history[-1].stone == BLACK:
        return game.undo()
    return True


def run_game(
    game: Game,
    input_fn: InputFn = input,
    output_fn: OutputFn = print,
    ai: AI | None = None,
) -> int:
    """Run the interactive game loop."""
    if game.mode == MODE_PVE and ai is None:
        ai = AI(WHITE, "medium")
    output_fn("输入 help 查看命令。")
    while True:
        output_fn("")
        output_fn(render_board(game.board, game.last_move))
        output_fn(status_text(game))

        if game.is_over:
            output_fn(result_text(game))
            answer = _ask(input_fn, "输入 restart 重开，quit 退出: ")
            if answer is None:
                return 0
            command = answer.strip().lower()
            if command == "quit":
                return 0
            if command == "restart":
                game.reset()
                output_fn("已重开")
                continue
            output_fn("错误: 棋局已结束，请输入 restart 或 quit")
            continue

        answer = _ask(input_fn, "请输入坐标或命令: ")
        if answer is None:
            return 0
        text = answer.strip()
        if not text:
            output_fn("错误: 请输入 H8 或 undo/restart/quit/help")
            continue

        command = text.lower()
        if command == "quit":
            return 0
        if command == "help":
            output_fn(HELP_TEXT)
            continue
        if command == "undo":
            if _undo_last(game):
                output_fn("已悔棋")
            else:
                output_fn("错误: 没有可悔的棋")
            continue
        if command == "restart":
            game.reset()
            output_fn("已重开")
            continue

        coordinate = parse_coordinate(text, game.size)
        if coordinate is None:
            output_fn("错误: 坐标无效，请输入 H8 这样的坐标")
            continue

        result = game.play(*coordinate)
        if not result.ok:
            output_fn(f"错误: {result.message}")
        elif game.mode == MODE_PVE and game.status == PLAYING and ai is not None:
            ai_move = ai.choose_move(game.board)
            if ai_move is None:
                output_fn("AI 没有合法落点")
            else:
                ai_row, ai_col = ai_move
                ai_result = game.play(ai_row, ai_col)
                if ai_result.ok:
                    output_fn(f"AI 落子: {format_coordinate(ai_row, ai_col, game.size)}")
                else:
                    output_fn(f"错误: AI 落子失败: {ai_result.message}")


def main(input_fn: InputFn = input, output_fn: OutputFn = print) -> int:
    """Entry point used by ``python -m gomoku`` and the console script."""
    output_fn("Gomoku Lab")
    output_fn("")
    mode = select_mode(input_fn, output_fn)
    if mode is None:
        return 0
    difficulty = "medium"
    if mode == MODE_PVE:
        selected = select_difficulty(input_fn, output_fn)
        if selected is None:
            return 0
        difficulty = selected
    ai = AI(WHITE, difficulty) if mode == MODE_PVE else None
    return run_game(Game(mode), input_fn, output_fn, ai)
