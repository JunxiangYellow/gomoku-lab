# 09 · GitHub Flow 复盘

记录 `gomoku-lab` 从工程骨架到 `v0.1.0` 发布的实际流程，以及 Issue / PR / Release 模板的使用情况。

## 1. 实际流程

| 阶段 | Issue | 分支 | PR | 合并结果 |
| --- | --- | --- | --- | --- |
| 工程骨架与 CI | #1 | `chore/1-bootstrap` | #2 | `33f2aca` |
| 棋盘与胜负判断 | #3 | `feature/3-board-rules` | #4 | `ca8dc4e` |
| CLI 双人对战 | #5 | `feature/5-cli` | #6 | `d3c8174` |
| 基础 AI 与人机模式 | #7 | `feature/7-basic-ai` | #8 | `085f706` |
| 发布 `v0.1.0` | #9 | `chore/9-release-v0.1.0` | #10 | `f113804` |

发布结果：

- tag：`v0.1.0`（附注 tag）
- Release：<https://github.com/JunxiangYellow/gomoku-lab/releases/tag/v0.1.0>
- 发布提交：`f113804`
- 发布前验证：80 个测试通过，覆盖率 100%，ruff check / format 通过
- 合并后 `main` CI：通过

## 2. 每一步为什么这样做

1. **先开 Issue**：把背景、范围、验收标准、非目标写清楚，避免“边写边改需求”。
2. **从最新 `main` 建分支**：分支名带 Issue 编号，PR 和提交都能反查任务。
3. **本地先验证再提交**：ruff、测试、覆盖率通过后再 push，减少 PR 上的来回。
4. **PR 用 `Closes #N`**：功能或修复 PR 合并时自动关闭对应 Issue。
5. **发布 PR 用 `Refs #N`**：发布 Issue 要等 tag 和 Release 验证完再手动关闭，不能被 PR 提前关掉。
6. **合并后再打 tag**：tag 指向 `main` 上的发布提交，不在功能分支上打 tag。
7. **Release 验证后再收尾**：安装、启动、tag、Release 都确认后，再关闭发布 Issue。

## 3. 模板实际效果

### Issue 模板

仓库里有：

- `.github/ISSUE_TEMPLATE/feature_request.yml`
- `.github/ISSUE_TEMPLATE/bug_report.yml`
- `.github/ISSUE_TEMPLATE/task.yml`
- `.github/ISSUE_TEMPLATE/config.yml`

本次用 `gh issue create` 按模板结构填写正文，字段包括背景、范围、验收标准、非目标和建议分支。这样能保证信息完整，但**网页版 Issue Form 的必填校验、下拉框和自动标签还没有逐项点击验证**，这是下一轮可以补的项。

### PR 模板

`.github/pull_request_template.md` 提供了变更内容、为什么、如何验证、风险与回滚、验收清单。实际 PR 描述按这个结构写，审查时能快速看到验证命令和结果。

### Release 说明

本次 Release 说明按“功能、安装与运行、验证结果、已知限制、文档”组织。Release 说明适合写用户能直接使用的信息，不需要复制完整 PR 描述。

## 4. 分支保护和 tag 保护

`main` 已启用：

- required check：`test`
- strict：合并前要求分支基于最新 `main`
- enforce admins：管理员也不能绕过
- 禁止强推和删除
- 要求对话解决
- required approving review count：0（个人项目，不强制他人 review）

`v*` tag 已启用规则集 `protect-release-tags`：

- 禁止删除
- 禁止更新
- 无 bypass actor

## 5. 遇到的问题

- `gh issue create --assignee @me` 在 PowerShell 下被当成 splatting，改为显式用户名后成功。
- `rules.py` 最初从包 `__init__` 导入 `Board`，造成导入错误；改为从 `.board` 导入。
- 网络不稳定时，`gh pr merge` 可能返回 RPC 错误，但合并实际已经完成；应先用 `gh pr view` 核实状态，不要盲目重试。
- GitHub Actions 出现 Node.js 20 弃用警告；不影响当前构建，后续可升级 action 版本。

## 6. 下一步

- 用网页新建一个测试 Issue，实际验证 Issue Forms 的必填项和标签。
- 用网页创建一次 PR，观察 PR 模板和分支保护提示。
- 如果要继续做功能，优先考虑 `v0.2.0`：AI Level 2、CLI 体验优化或 GUI。
- 不建议为了练习 hotfix 故意制造 Bug；等真实问题出现后再走 `v0.1.1`。
