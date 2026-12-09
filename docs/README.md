# Gomoku Lab 资料包

这是五子棋练习项目的资料包。项目代码位于仓库根目录，规则、架构、测试和流程记录集中在本目录。

## 内容

| 文件 | 内容 |
| --- | --- |
| [00-brief.md](00-brief.md) | 项目目标、MVP、非目标、技术选型、里程碑 |
| [01-rules.md](01-rules.md) | 棋盘、自由规则、连珠变体、胜负判断、边界情况 |
| [02-architecture.md](02-architecture.md) | 模块划分、数据模型、接口、依赖方向、打包 |
| [03-ai.md](03-ai.md) | 基础 AI、棋型评分、Minimax、威胁空间搜索、AI 测试 |
| [04-ui.md](04-ui.md) | CLI 布局、命令、可访问性、可选 Pygame/Web |
| [05-testing.md](05-testing.md) | 测试矩阵、覆盖率、CI、手动验收、回归规则 |
| [06-sources.md](06-sources.md) | 规则/算法/开源项目资料、许可证、引用建议 |
| [07-backlog.md](07-backlog.md) | Issue 草案、验收标准、分支建议 |
| [08-template-test.md](08-template-test.md) | 模板测试计划、记录表、评价标准、复盘问题 |
| [09-flow-retrospective.md](09-flow-retrospective.md) | 从 Issue 到 `v0.1.0` Release 的实际流程复盘 |

## 推荐阅读顺序

1. `00-brief.md`
2. `01-rules.md`
3. `02-architecture.md`
4. `07-backlog.md`
5. `05-testing.md`
6. `03-ai.md` / `04-ui.md`（按需）
7. `06-sources.md`（需要引用或复用代码时）
8. `08-template-test.md`（开始跑流程时）
9. `09-flow-retrospective.md`（完成第一轮发布后）

## 使用方式

- 建新仓库后，把整个 `docs/` 目录放进项目根目录。
- 代码实现按 `07-backlog.md` 的 Issue 逐个做，不要一次性写完。
- 模板测试按 `08-template-test.md` 记录，不要只凭印象判断“好用/不好用”。
- 第一轮发布后的实际流程和问题记录在 `09-flow-retrospective.md`。

## 重要决策

- MVP 采用 **15×15 freestyle Gomoku（自由五子棋）**：5 个或更多连续棋子即胜，无禁手。
- MVP 只做 **Python CLI**，不做 Pygame/Web。
- MVP 的 AI 只做 **Level 1**：立即取胜、堵截、基础棋型评分；不做 Minimax。
- 代码只在明确要求时实现；本资料包不包含实现代码。

## 许可证提醒

开源项目参考前请先看 `06-sources.md` 的许可证表：

- MIT / BSD：可复用，但保留版权声明。
- 无许可证：默认保留所有权利，不要复制代码。
- GPL / MPL：先确认兼容性，不要直接混入 MIT 项目。
- 论文和网站：引用观点和链接，不要大段复制。
