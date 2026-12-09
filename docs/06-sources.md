# 06 · 资料与许可证

> 资料整理日期：2026-12-10。链接和许可证可能变化，正式复用前请重新核对。

## 1. 规则类资料

| 资料 | 链接 | 用途 | 注意 |
| --- | --- | --- | --- |
| Renju International Federation 规则说明 | <https://renju.se/rif/r1rulhis.htm> | 连珠规则、禁手、开局规则的权威说明 | 引用和摘要；不要整段复制 |
| RIF 规则全文（较早版本） | <https://old.renju.net/study/rifrules.php> | 禁手判定、比赛规则细节 | 较早版本，和最新规则可能有差异 |
| ICGA Go-Moku 家族 | <https://icga.org/icga/games/go-moku/> | 五子棋/连珠规则概览、比赛变体 | 用于理解规则差异 |
| Gomoku.com 规则页 | <https://gomoku.com/zh-cn/how-to-play/> | 自由规则和连珠的通俗对比 | 商业网站，作为入门参考 |
| Gomoku.net 规则指南 | <https://gomoku.net/how-to-play/gomoku-rules-complete-beginners-guide-to-five-in-a-row.html> | 15×15 棋盘、自由规则、平局 | 注意“标准规则”定义可能与其他网站不同 |
| Mistboard 自由规则 | <https://mistboard.com/rules/gomoku> | 自由规则、长连算胜、坐标 | 适合 MVP 规则参考 |

### 规则资料的取舍

- MVP 以“自由规则、5 个或更多算胜、无禁手”为准。
- 连珠规则只作为后续扩展，不混入 MVP。
- 不同网站对“长连是否算胜”定义不同；以本项目 `01-rules.md` 为准。

## 2. AI 与算法资料

| 资料 | 链接 | 用途 | 注意 |
| --- | --- | --- | --- |
| Allis 等，*Go-Moku Solved by New Search Techniques* | <https://aaai.org/papers/0001-go-moku-solved-by-new-search-techniques/> | 威胁空间搜索、证明数搜索、Victoria | 论文受版权保护；引用观点，不复制全文 |
| 论文 PDF | <http://aaai.org/Papers/Symposia/Fall/1993/FS-93-02/FS93-02-001.pdf> | 原始论文 | 同上 |
| UC Irvine 解题摘要 | <https://ics.uci.edu/~eppstein/cgt/gomoku.html> | 快速理解“五子棋已被解”的结论 | 摘要，不是完整论文 |
| Gomocup 开发者资源 | <https://gomocup.org/download-for-developers/> | 多个引擎、协议、开源项目入口 | 各引擎许可证不同，逐项核对 |
| 威胁空间搜索通俗解释 | <https://gomokuplay.com/blog/the-science-of-gomoku/> | 理解 VCF/VCT、威胁空间搜索的直觉 | 博客，作为辅助阅读 |

### 关键结论

- 常见 15×15 自由五子棋在理论上是先手必胜；Allis 等人用威胁空间搜索和证明数搜索建立了这个结论。
- 这不意味着 MVP 的 AI 要“完美求解”；相反，MVP 只需要基础 AI。
- 威胁空间搜索适合进阶，不适合首个版本。

## 3. 开源项目参考

以下星数和最后推送时间来自 GitHub API 查询（2026-12-10 前后）。

| 项目 | 许可证 | 星数 | 最后推送 | 可参考内容 | 使用建议 |
| --- | --- | --- | --- | --- | --- |
| `junxiaosong/AlphaZero_Gomoku` | MIT | 3,637 | 2024-04-24 | AlphaZero、MCTS、自对弈训练 | 进阶参考；不要直接复制训练代码 |
| `cloxnu/Omega_Gomoku_AI` | MIT | 51 | 2020-04-10 | MCTS、策略价值网络 | 进阶参考 |
| `michaelnny/alpha_zero` | MIT | 194 | 2024-10-26 | PyTorch AlphaZero、Go/Gomoku | 进阶参考 |
| `whyb/Gomoku-AI` | BSD-3-Clause | 60 | 2026-09-18 | PyTorch AlphaZero 实现 | 可参考结构；保留版权声明 |
| `SpongeBaby-124/Gomoku-Terminal-Game` | MIT | 2 | 2026-01-02 | 终端 UI、Minimax + Alpha-Beta | 可参考终端交互；代码量较小 |
| `lihongxun945/gobang` | 无许可证 | 1,824 | 2026-09-17 | JS 五子棋 AI、Alpha-Beta 教程 | 只读参考；不要复制代码 |
| `HaloOrangeWang/PythonGomoku` | 无许可证 | 149 | 2024-07-19 | Python/Pygame 五子棋 | 只读参考；不要复制代码 |

链接：

- <https://github.com/junxiaosong/AlphaZero_Gomoku>
- <https://github.com/cloxnu/Omega_Gomoku_AI>
- <https://github.com/michaelnny/alpha_zero>
- <https://github.com/whyb/Gomoku-AI>
- <https://github.com/SpongeBaby-124/Gomoku-Terminal-Game>
- <https://github.com/lihongxun945/gobang>
- <https://github.com/HaloOrangeWang/PythonGomoku>

### 许可证判断

- **MIT / BSD-3-Clause**：可以复用代码，但必须保留版权声明和许可证文本；不要删除原作者信息。
- **无许可证**：默认“保留所有权利”，不能复制代码进你的项目；只能阅读思路，自己重写。
- **GPL / MPL / 其他 copyleft**：复用前必须确认许可证兼容性；不要把 GPL 代码直接放进 MIT 项目。
- **论文、网站、博客**：受版权保护；可以引用观点和链接，不要大段复制。

本项目的建议是：**只参考结构和算法思想，不直接复制别人的代码**。这样许可证风险最低，也更能练习自己的实现。

## 4. 工程类资料

| 资料 | 链接 | 用途 |
| --- | --- | --- |
| Python `unittest` | <https://docs.python.org/3/library/unittest.html> | 标准库测试框架 |
| coverage.py | <https://coverage.readthedocs.io/> | 覆盖率 |
| ruff | <https://docs.astral.sh/ruff/> | lint 和格式化 |
| Conventional Commits | <https://www.conventionalcommits.org/> | commit message 规范 |
| Semantic Versioning | <https://semver.org/> | 版本号规则 |
| GitHub Flow | <https://docs.github.com/en/get-started/using-github/github-flow> | 分支和 PR 流程 |
| Pygame | <https://www.pygame.org/docs/> | 可选 GUI |
| Python curses | <https://docs.python.org/3/library/curses.html> | 可选全屏终端界面 |
| Python argparse | <https://docs.python.org/3/library/argparse.html> | 可选命令行参数 |

## 5. 资料质量分级

| 等级 | 资料类型 | 用法 |
| --- | --- | --- |
| A | 官方规则组织、同行评议论文、官方文档 | 作为规则/算法/工程的主要依据 |
| B | 维护良好的开源项目、技术博客 | 参考结构和实现思路 |
| C | 商业规则网站、普通博客 | 只做入门理解，交叉验证 |
| D | 无许可证代码、来源不明的截图/代码 | 不复制，不作为依据 |

## 6. 需要后续核对的点

- 连珠最新比赛规则和禁手判定细节：以 RIF 最新文档为准。
- 开源项目许可证：复用前重新查询 `LICENSE` 文件。
- 论文结论的适用规则变体：不同变体（自由规则、正好五子、连珠）结论不同。
- 第三方网站对“标准规则”的定义：不要直接当作本项目规则。

## 7. 引用建议

写文档或 README 时：

- 规则：引用 RIF/ICGA 或本项目 `01-rules.md`。
- AI：引用 Allis 论文和 UCI 摘要。
- 代码参考：列出项目链接、许可证、你实际参考了什么。
- 不要写“参考了某项目”却不说明许可证和复用范围。
