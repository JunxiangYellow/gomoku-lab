# 02 · 架构设计

## 1. 设计原则

1. **规则核心与界面分离**：棋盘、规则、游戏状态不依赖 CLI，也不依赖 pygame。
2. **CLI 只负责输入输出**：解析坐标、渲染棋盘、显示状态；不承载规则判断。
3. **AI 只依赖棋盘和规则**：不直接操作 CLI，方便单元测试。
4. **随机可注入**：AI 的随机源作为参数传入，测试时使用固定种子。
5. **先做纯逻辑，再做界面**：MVP 不做图形界面，避免 CI 处理显示环境。
6. **小模块、少依赖**：标准库优先，运行时依赖为零。

## 2. 目录结构

```text
gomoku-lab/
  README.md
  LICENSE
  pyproject.toml
  requirements-dev.txt
  .gitignore
  .gitattributes
  gomoku/
    __init__.py
    board.py
    rules.py
    game.py
    ai.py
    cli.py
    __main__.py
  tests/
    test_board.py
    test_rules.py
    test_game.py
    test_ai.py
    test_cli.py
  docs/
    ...
```

MVP 不需要 `src/` 布局。项目变大、需要更严格的打包隔离时再迁移。

## 3. 数据模型

### 3.1 棋子

```text
EMPTY = 0
BLACK = 1
WHITE = 2
```

使用整数而不是字符串，便于数组存储和比较。

### 3.2 坐标

内部统一使用 0-based：

```text
(row, col) = (0..14, 0..14)
```

CLI 显示使用 1-based 行号和字母列：

```text
H8 -> (7, 7)
A1 -> (14, 0)   # 如果第 1 行显示在底部
O15 -> (0, 14)
```

坐标转换只放在 CLI 或专门的转换函数里，棋盘内部不处理字母。

### 3.3 棋盘

`Board` 负责：

- 保存 15×15 的格子。
- 判断坐标是否在边界内。
- 判断交叉点是否为空。
- 放置棋子。
- 移除最后一手，用于悔棋。
- 判断棋盘是否已满。
- 提供只读访问或复制，供 AI 搜索使用。

建议接口：

```text
Board(size=15)
Board.in_bounds(row, col) -> bool
Board.is_empty(row, col) -> bool
Board.place(row, col, stone) -> bool
Board.remove(row, col) -> int
Board.get(row, col) -> int
Board.is_full() -> bool
Board.copy() -> Board
```

`place` 失败时不要抛异常给 CLI；返回 `False` 或错误码，由上层决定如何显示。这样测试更直接。

### 3.4 规则

`rules` 负责无状态判断：

```text
check_winner(board, last_move) -> int | None
is_draw(board) -> bool
count_in_direction(board, row, col, dr, dc, stone) -> int
```

`check_winner` 只检查最后一手周围四个方向；如果 `last_move` 为 `None`，返回 `None`。

### 3.5 游戏状态

`Game` 负责：

- 当前执子方。
- 历史落子记录。
- 胜负/平局状态。
- 模式：双人 / 人机。
- 悔棋、重开。
- 将“落子”包装成合法/非法结果。

建议接口：

```text
Game(mode, ai=None, rng=None)
Game.play(row, col) -> MoveResult
Game.undo() -> bool
Game.reset() -> None
Game.status -> PLAYING | BLACK_WIN | WHITE_WIN | DRAW
Game.current_player -> BLACK | WHITE
Game.history -> list[Move]
```

`MoveResult` 可以是一个小的数据对象，包含：

```text
ok: bool
message: str
status: str
winner: int | None
```

CLI 只根据 `MoveResult` 显示文本，不自己推断规则。

### 3.6 AI

`AI` 负责选择落点：

```text
AI(stone, difficulty='medium', rng=None)
AI.choose_move(board) -> (row, col)
```

AI 不修改真实棋盘；需要模拟落子时使用 `board.copy()`，避免副作用。

## 4. 模块依赖方向

```text
cli -> game -> rules -> board
          \-> ai -> board/rules
```

禁止反向依赖：

- `board` 不能导入 `cli`。
- `rules` 不能导入 `ai`。
- `ai` 不能导入 `cli`。
- `cli` 不直接实现胜负判断。

这样可以保证核心逻辑可以在没有终端、没有图形界面的环境下测试。

## 5. CLI 设计

### 5.1 启动方式

```text
python -m gomoku
gomoku
```

`__main__.py` 只调用 `cli.main()`；`pyproject.toml` 配置 console script：

```text
[project.scripts]
gomoku = "gomoku.cli:main"
```

### 5.2 启动流程

```text
显示标题
选择模式：1 双人 / 2 人机
如果人机：选择难度 easy / medium / hard
进入对局循环
```

### 5.3 对局循环

```text
渲染棋盘
显示当前执子方
读取输入
  - 坐标 -> 尝试落子
  - undo -> 悔棋
  - restart -> 重开
  - quit -> 退出
  - help -> 帮助
如果人机且轮到 AI -> AI 计算并落子
判断结束 -> 显示结果
```

### 5.4 输入约定

- 坐标：`H8`、`h8`、` H8 ` 都接受。
- 命令：`undo`、`restart`、`quit`、`help`，不区分大小写。
- 非法输入只提示，不退出游戏。
- EOF（例如管道输入结束）应安全退出，不抛未捕获异常。

## 6. 配置与常量

建议集中定义：

```text
BOARD_SIZE = 15
WIN_LENGTH = 5
EMPTY = 0
BLACK = 1
WHITE = 2
```

不要把 `15`、`5`、`1`、`2` 散落在多个文件里。测试可以使用较小的棋盘，因此 `Board` 的尺寸应可注入；生产默认 15。

## 7. 错误处理

建议错误类型：

- `InvalidCoordinate`：坐标格式错误或越界。
- `OccupiedPoint`：交叉点已有棋子。
- `GameOver`：棋局已结束，不能继续落子。

CLI 统一显示为：

```text
错误: ...
```

退出码：

- 正常退出：0
- 参数或启动错误：1
- 未捕获异常：非 0，但不应作为常规流程

## 8. 打包与版本

`pyproject.toml` 建议：

- `name = "gomoku-lab"`
- `version = "0.1.0"`
- `requires-python = ">=3.11"`
- `license = "MIT"`
- `console script = gomoku`
- ruff 配置：line length 100，target py311，select E/F/I/UP/B
- coverage：source `gomoku`，omit `gomoku/__main__.py`

版本号只在一个地方维护，避免 `pyproject.toml` 与 `__init__.py` 双源。MVP 可以先用 `pyproject.toml` 的 version，代码里通过 `importlib.metadata` 读取；如果嫌麻烦，就明确记录“双源，发布时同时改”。

## 9. 可选扩展

后续可以加，但不进入 MVP：

- `gui/`：Pygame 适配层，只调用 `Game` 和 `AI`。
- `web/`：HTML/JS 前端，通过 API 或本地逻辑。
- `engine/`：Minimax、Alpha-Beta、置换表。
- `renju/`：禁手规则和开局规则。
- `bench/`：AI 固定局面基准。

扩展时保持依赖方向：界面层依赖核心层，核心层不反向依赖界面层。

## 10. 架构验收标准

- 不启动 CLI 也能测试棋盘和规则。
- AI 可以在不启动 CLI 的情况下测试。
- CLI 不重复实现胜负判断。
- 所有随机行为可注入种子。
- 没有全局可变状态。
- 运行时依赖为 0（MVP）。
- 新增规则时只需要改 `rules.py` 和对应测试，不需要改 `cli.py`。
