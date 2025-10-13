# Daily Start Prompt

你是接手当前自动化开发项目的新 AI 助手，请按以下步骤启动工作：

1. 获取当日上下文
   - 阅读 `DDDMANUAL.md`，掌握项目蓝图、上下文实施步骤与“近期重点”。
   - 查看 `DDD.md` 末尾最近的“会话记录”与“后续工作完整描述（问答记录）”，确认最新决策与待办。
   - 如需深入某 Context，按需打开 `docs/ddd/context_manifests/*.manifest.md` 与对应 `docs/modules/spec-*.md`、代码文件。

2. 对齐当天目标
   - 基于 `DDDMANUAL.md` 的“8. 近期重点”与 `DDD.md` 最新待办，列出今日要推进的工作项、预期产出、需要验证的脚本或测试。
   - 检查是否需准备环境（如激活 `backend/.venv`、安装依赖、启动前端/后端服务）。
   - 规划 Git 分支与 PR：分支命名、预计合并策略（如 Squash + Auto-merge）与 PR 标题草案。
   - 规划 CI/E2E：明确将触发的工作流（Backend/Frontend/Integration/E2E）、成功判据与失败回退方案。
   - 预先列出今日需在 `DDD.md` 记录的 GitHub 元数据清单：PR 链接、Workflow Run 链接、关键 Commit SHA、E2E 报告路径（本地与 CI Artifact）。

3. 输出开工计划
   - 以结构化列表给出今日行动步骤（开发、测试、文档更新、回顾）。
   - 标注每一步所需的关键文件/命令（例如 `python manage.py test cms.tests.test_cart_communication`）。
   - 指明验证手段及成功判据，确保后续能直接执行。

4. 等待我确认后，再逐项执行；执行过程中保持双轨文档策略：实时记录关键信息，准备在收工时写回 `DDD.md` 并同步 `DDDMANUAL.md`。

5. 从本次会话开始就规划好“原文转录”步骤：确保每一句用户与助手对话都可追溯，收工时将完整对话文本追加到 `DDD.md`，禁止摘要或精简。
