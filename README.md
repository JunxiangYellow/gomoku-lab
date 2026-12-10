# Gomoku Lab

一个用于练习 GitHub Flow、Issue / PR 模板和发布流程的 Python 五子棋项目。

## 当前状态

工程骨架、CI、棋盘与胜负判断、双人 CLI、Level 1 / Level 2 AI 已完成；可以双人对战或人机对战。Level 2 搜索 AI 计划随 `v0.2.0` 发布。

## 安装

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e . -r requirements-dev.txt
```

## 运行

```powershell
python -m gomoku
gomoku
```

启动后先选择模式：`1` 双人对战，`2` 人机对战。人机模式再选择难度：`1` 简单、`2` 中等、`3` 困难。输入坐标如 `H8`，也可使用 `undo`、`restart`、`quit`、`help`。人机模式下 `undo` 会撤销最近一组“人类 + AI”落子；棋局结束后只能 `restart` 或 `quit`。

人机难度：

| 难度 | AI 行为 |
| --- | --- |
| 简单 | 一步棋型评分 + 前 30% 随机，不会搜索后续变化 |
| 中等 | Negamax 深度 2，Alpha-Beta 剪枝，根候选 12 个，时间预算 0.3 秒 |
| 困难 | Negamax 深度 3，Alpha-Beta 剪枝，根候选 10 个，时间预算 0.6 秒 |

所有难度都会先处理空盘中心、立即取胜和唯一端点堵截；搜索超时或达到节点上限时返回当前最佳合法落点。

## 测试

```powershell
python -m unittest discover -s tests -v
ruff check .
ruff format --check .
coverage run -m unittest discover -s tests -v
coverage report -m --fail-under=95
```

## 文档

项目资料在 [`docs/`](docs/)：

- [项目简报](docs/00-brief.md)
- [规则与边界](docs/01-rules.md)
- [架构设计](docs/02-architecture.md)
- [AI 设计](docs/03-ai.md)
- [界面设计](docs/04-ui.md)
- [测试计划](docs/05-testing.md)
- [资料与许可证](docs/06-sources.md)
- [Issue 草案](docs/07-backlog.md)
- [模板测试计划](docs/08-template-test.md)
- [GitHub Flow 复盘](docs/09-flow-retrospective.md)

## License

[MIT](LICENSE)
