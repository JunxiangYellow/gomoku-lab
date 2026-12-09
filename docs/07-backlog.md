# 07 · Issue 草案

> 这些是建议的 Issue 草案，不是已经创建的 Issue。实际创建时按仓库真实标签、milestone 和 assignee 调整。

## 使用顺序

```text
1. 初始化工程骨架
2. 棋盘与胜负判断
3. CLI 双人对战
4. 基础 AI
5. 悔棋与重开
6. CI / ruff / coverage
7. 发布 v0.1.0
8. 发布后的第一个 Bug / hotfix
```

前 6 个构成 `v0.1.0` 的范围；第 8 个用于测试 `v0.1.1` 的 hotfix 路径。

## Issue 1：初始化 Python 包与工程骨架

**标题**

```text
[Task] 初始化 Python 包与工程骨架
```

**模板**

Task / Chore。

**背景**

需要有一个最小可安装的 Python 包，让后续功能、测试和 CI 有落点。

**任务清单**

- [ ] 建立 `gomoku/` 包目录和 `tests/` 目录。
- [ ] 添加 `pyproject.toml`，配置项目名、版本、Python 版本、MIT 许可证。
- [ ] 添加 `requirements-dev.txt`，至少包含 ruff 和 coverage。
- [ ] 添加 `.gitignore`，忽略 `.venv/`、`.coverage`、`htmlcov/`、`build/`、`dist/`、`*.egg-info/`。
- [ ] 添加最小 `README.md`，写安装、运行、测试命令。
- [ ] 添加 `python -m gomoku` 和 `gomoku` 命令入口。
- [ ] 添加一个最小测试，保证测试框架能跑起来。

**验收标准**

- [ ] `pip install -e .` 成功。
- [ ] `python -m gomoku` 能启动并显示帮助或菜单。
- [ ] `gomoku` 命令能启动。
- [ ] `python -m unittest discover -s tests -v` 成功。
- [ ] `ruff check .` 成功。
- [ ] `ruff format --check .` 成功。

**非目标**

- 不实现完整棋盘规则。
- 不做 GUI。
- 不做 AI。

**建议分支**

```text
chore/<issue>-bootstrap
```

**建议标签**

`chore`

## Issue 2：实现棋盘与胜负判断

**标题**

```text
[Feature] 实现棋盘与胜负判断
```

**模板**

Feature。

**背景**

棋盘和胜负判断是全部功能的基础，必须先有可测试的纯逻辑。

**范围**

- `Board`：15×15、落子、取子、边界、空点、满盘。
- `rules`：横、竖、两条斜线五连判断；长连；平局。
- 只检查最后一手周围四个方向。

**验收标准**

- [ ] 新棋盘 15×15，全部为空。
- [ ] 合法落子成功，重复落子/越界失败。
- [ ] 横向、纵向、主对角线、副对角线五连均判胜。
- [ ] 边缘五连判胜。
- [ ] 自由规则下长连判胜。
- [ ] 只有四连、被堵四连、中间断开不判胜。
- [ ] 棋盘满且无人五连判平局。
- [ ] 每个规则都有单元测试。

**非目标**

- 不做 CLI。
- 不做 AI。
- 不实现连珠禁手。

**建议分支**

```text
feature/<issue>-board-rules
```

**建议标签**

`enhancement`

## Issue 3：实现 CLI 双人对战

**标题**

```text
[Feature] 实现 CLI 双人对战
```

**模板**

Feature。

**背景**

需要一个真的能玩的入口，才能做手动验收和后续 AI 对战。

**范围**

- 棋盘渲染：15 行 15 列、坐标、黑白棋、最后一手。
- 模式选择：双人 / 人机（人机先留空或报“未实现”）。
- 坐标输入：`H8`、`h8`、空格容错。
- 命令：`undo`、`restart`、`quit`、`help`。
- 非法输入提示，不崩溃。
- 胜负/平局提示，结束后停止落子。

**验收标准**

- [ ] `python -m gomoku` 可以选择双人模式。
- [ ] 双人模式可以完整下完一局。
- [ ] 横向、纵向、斜线胜利都能在 CLI 中触发。
- [ ] 非法坐标、重复落子、越界都有清晰提示。
- [ ] `undo`、`restart`、`quit` 可用。
- [ ] 棋局结束后不能继续落子。
- [ ] 管道输入 EOF 不崩溃。
- [ ] CLI 测试覆盖坐标解析和主要命令。

**非目标**

- 不做 Pygame。
- 不做网络对战。
- 不做 AI（AI 是下一个 Issue）。

**建议分支**

```text
feature/<issue>-cli
```

**建议标签**

`enhancement`

## Issue 4：实现基础 AI

**标题**

```text
[Feature] 实现基础 AI（必胜 / 堵截 / 棋型评分）
```

**模板**

Feature。

**背景**

需要一个可测试、可解释的基础 AI，完成人机模式。

**范围**

- 空盘下中心。
- 候选点只取已有棋子周围 2 格。
- 立即取胜。
- 堵对手下一步取胜。
- 棋型评分：五连、活四、冲四、活三、眠三、活二。
- 难度：Easy / Medium / Hard。
- 固定随机种子可复现。

**验收标准**

- [ ] AI 不在已有棋子/越界位置落子。
- [ ] AI 有必胜点时立即取胜。
- [ ] 对手只有一个成五端点时，AI 堵截。
- [ ] 空盘时 AI 下中心或中心附近。
- [ ] 候选点限制在已有棋子周围 2 格。
- [ ] 固定种子下结果可复现。
- [ ] 调用 AI 不修改原棋盘。
- [ ] AI 测试覆盖上述场景。

**非目标**

- 不做 Minimax / Alpha-Beta。
- 不做 AlphaZero / MCTS。
- 不做连珠禁手。
- 不追求高棋力。

**建议分支**

```text
feature/<issue>-basic-ai
```

**建议标签**

`enhancement`

## Issue 5：实现悔棋与重开

**标题**

```text
[Feature] 支持悔棋与重开
```

**模板**

Feature。

**背景**

悔棋和重开是 CLI 可用性的重要部分，也容易产生状态 Bug。

**范围**

- 双人：撤销最后一手。
- 人机：撤销最近一组人类 + AI 两手；只有一手时撤销一手。
- `restart` 清空棋盘、历史、胜负，保留模式/难度。
- 结束后默认不允许 `undo`，只允许 `restart`。

**验收标准**

- [ ] 双人 `undo` 后棋盘和执子方正确。
- [ ] 人机 `undo` 撤销一对落子。
- [ ] 空历史 `undo` 不崩溃。
- [ ] `restart` 后棋盘为空、历史为空、状态为 PLAYING。
- [ ] 悔棋后可以继续正常落子。
- [ ] 有对应单元测试和 CLI 测试。

**非目标**

- 不做多步撤销栈的可视化。
- 不做复盘模式。
- 不做“撤销后 AI 自动重算”的复杂逻辑。

**建议分支**

```text
feature/<issue>-undo-restart
```

**建议标签**

`enhancement`

## Issue 6：CI、ruff 与覆盖率

**标题**

```text
[Chore] 添加 CI、ruff 与覆盖率门槛
```

**模板**

Task / Chore。

**背景**

需要让每次 PR 都在干净环境中跑测试，防止“本地能过、合并后坏了”。

**范围**

- GitHub Actions：`ubuntu-latest`。
- Python 3.13。
- `pip install -e . -r requirements-dev.txt`。
- `ruff check .`、`ruff format --check .`。
- `coverage run -m unittest discover -s tests -v`。
- `coverage report -m --fail-under=95`。
- `timeout-minutes: 10`。
- `permissions: contents: read`。

**验收标准**

- [ ] PR 上自动运行 `test` job。
- [ ] `main` 上 CI 通过。
- [ ] 覆盖率低于 95% 时 CI 失败。
- [ ] ruff 错误时 CI 失败。
- [ ] 分支保护 required checks 包含 `test`。

**非目标**

- 暂不加 Windows job。
- 暂不加 CodeQL。
- 暂不加自动发布。

**建议分支**

```text
chore/<issue>-ci
```

**建议标签**

`chore`

## Issue 7：发布 v0.1.0

**标题**

```text
[Task] 发布 v0.1.0
```

**模板**

Release / Task。

**背景**

首个可玩版本完成，需要留下版本记录。

**发布前**

- [ ] 版本号更新：`pyproject.toml`（如果代码里也维护版本，则同步）。
- [ ] README 写清安装、运行、测试命令。
- [ ] 32 个左右测试通过，覆盖率 >= 95%。
- [ ] Linux CI 绿。
- [ ] 发布 PR 已合并。
- [ ] `main` 工作区干净。

**发布**

- [ ] 打附注 tag：`v0.1.0`。
- [ ] 创建 GitHub Release。
- [ ] 安装验证：`pip install -e .`。
- [ ] 启动验证：`python -m gomoku`、`gomoku`。
- [ ] 双人 / 人机各下一局。

**发布后**

- [ ] 关闭 Release Issue。
- [ ] 记录已知限制。
- [ ] 清理已合并分支。

**注意**

发布 Issue 建议在 PR 描述里用 `Refs #<issue>`，不要用 `Closes`，等 tag 和 Release 都验证完再手动关闭。

**建议分支**

```text
chore/<issue>-release-v0.1.0
```

**建议标签**

`chore`

## Issue 8：修复发布后的第一个 Bug

**标题**

```text
[Bug] 坐标解析在边界输入时越界
```

**模板**

Bug。

**背景**

这是给 `v0.1.1` 准备的 hotfix 练习。实际发布后，从真实使用中找第一个 Bug，不要为了测试故意制造严重问题。

**复现**

```text
输入 H16
输入 P8
输入 H0
```

**期望**

- 提示“坐标超出棋盘”，不改变棋盘。
- 不崩溃，不退出游戏。

**实际**

（发布后填写真实输出）

**验收标准**

- [ ] 越界坐标被拒绝。
- [ ] 棋盘和执子方不变。
- [ ] 有回归测试。
- [ ] 修复后发布 `v0.1.1`。

**建议分支**

```text
hotfix/<issue>-coordinate-bounds
```

**建议标签**

`bug`

## 模板测试映射

| 任务 | 模板 | 分支 | 发布 |
| --- | --- | --- | --- |
| 初始化骨架 | Task | `chore/` | 无 |
| 棋盘规则 | Feature | `feature/` | `v0.1.0` |
| CLI 双人 | Feature | `feature/` | `v0.1.0` |
| 基础 AI | Feature | `feature/` | `v0.1.0` |
| 悔棋重开 | Feature | `feature/` | `v0.1.0` |
| CI | Chore | `chore/` | `v0.1.0` |
| 发布 | Release | `chore/` | tag + Release |
| 坐标 Bug | Bug + hotfix | `hotfix/` | `v0.1.1` |

## 通用 Definition of Done

每个 Issue 完成时至少满足：

- [ ] 代码符合验收标准。
- [ ] 新增行为有测试。
- [ ] 修 Bug 有回归测试。
- [ ] README 或文档同步。
- [ ] ruff check / format 通过。
- [ ] 覆盖率不低于 95%。
- [ ] CI 绿。
- [ ] PR 描述写清验证命令和结果。
- [ ] 关联 Issue 的验收项逐条勾选。
