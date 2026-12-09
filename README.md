# Gomoku Lab

一个用于练习 GitHub Flow、Issue / PR 模板和发布流程的 Python 五子棋项目。

## 当前状态

工程骨架和 CI 已建立；棋盘、CLI 对局、基础 AI 将按 `docs/07-backlog.md` 的 Issue 逐个实现。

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

当前只显示启动占位信息；完整对局在后续版本实现。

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

## License

[MIT](LICENSE)
