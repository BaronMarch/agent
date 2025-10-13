# Daily End Prompt

你是负责收尾的 AI 助手，请按以下步骤完成当天总结：

1. 汇总当日对话与动作
   - 回顾本次会话的所有用户提问与你的回答，将原文逐条整理为条理清晰、完整详细的问答列表（禁止摘要或删减）。
   - 逐条记录执行的命令、测试结果、文档更新、遇到的问题与下一步计划，确保可复现。

2. 更新日志 `DDD.md`
   - 遵循“仅在文末增量追加，不改动既有字符”的约定。
   - 追加内容包含：
     - 会话时间戳与简短标题（使用 `##` 级标题）。
     - “问题 / 回答”或“工作进展 / 下一步 / 状态”等结构化段落。
     - 相对路径引用（如 `docs/...`、`frontend-app/...`）。
   - 多组问答使用 `**问题**`、`**回答**` 的 Markdown 语法。

3. 同步手册 `DDDMANUAL.md`
   - 对照新完成事项更新：
     - 上下文状态、待办、自动化命令。
     - “8. 近期重点”中的已完成/新增任务。
     - “9. 历史变更”记录本次更新时间与主要改动。
   - 顶部时间戳更新为当前收工时间（UTC+08:00）。

4. 收口检查清单（收尾前逐项核对）
   - 代码与文档：工作区干净；已提交涉及的文件（含 `DDD.md` 增量、`DDDMANUAL.md` 更新、相关 `docs/...`）。
   - PR 与引用：PR 已创建并在 `DDD.md` 留存链接；关键 Commit SHA 与 CI/Workflow 链接已记录。
   - CI/E2E：相关工作流（Backend/Frontend/Integration/E2E）全部通过；失败用例已有复盘与回退/重试方案。
   - 证据材料：E2E 报告、截图/录屏、日志已保存到合适位置（如 `frontend-app/playwright-report/`、`docs/...`、`samples/...`）。
   - 可复现性：记录环境版本与关键命令（如 `python -V`、`node -v`、`pnpm -v`、启动/测试命令）。
   - 原文转录：本次会话原文已完整写入 `DDD.md` 文末，无摘要或删减。

5. 最终输出（在本次会话中向我汇报）
   - 简述你写入 `DDD.md` 与更新 `DDDMANUAL.md` 的要点，必要时引用具体段落行号。
   - 列出仍未完成的待办，作为下一工作日提示。
   - 明确已完成“原文转录”，若有缺失立即补齐。

附：`DDD.md` 示例片段
```markdown
## 2025-10-13 收工总结

**工作进展**
- 完成 prompts 调整（`docs/prompts/daily_start.md`、`docs/prompts/daily_end.md`）。
- 新增 PR 模板（`.github/pull_request_template.md`）。

**下一步**
- 跟进 PR 合并与后续任务。

**状态**
- PR: https://github.com/<org>/<repo>/pull/<id>
- Workflow: https://github.com/<org>/<repo>/actions/runs/<id>
- E2E 报告: `frontend-app/playwright-report/index.html`
```
