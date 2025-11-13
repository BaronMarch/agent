# Context Agent 作业模板

## 1. 基本信息
- **上下文名称**：例如 Catalog / Cart / Communication
- **迭代目标**：当前迭代需要交付的业务能力、技术改进或文档更新
- **关联文档（请先阅读 `docs/ddd/overview.md` 获取导航）**：
  - `docs/ddd/contexts.md` 对应段落
  - `docs/ddd/aggregates/<context>.md`
  - 模块规格：`docs/modules/spec-*.md`
  - 相关 ADR：`docs/adr/*.md`

## 2. 输入准备
- **领域术语**：查阅 `docs/GLOSSARY.md`，确保统一语言
- **现行实现**：阅读对应后端/前端代码路径（例如 `backend/cms/`、`frontend-app/src/modules/`）
- **契约/接口**：确认 `docs/API.md`、OpenAPI 片段或契约测试基线
- **约束条件**：性能/SLO、权限、安全策略（参考 `docs/SECURITY.md`、`docs/SECURITY_CHECKLIST.md`）

## 3. 工作流
1. **理解领域**
   - 同步业务背景、关键用例、领域不变量
   - 检查 `contexts.md`、聚合文档、现有 ADR
2. **设计/更新模型**
   - 明确聚合、值对象、领域服务、领域事件
   - 若有新决策，提交 ADR 草案
3. **实现与重构**
   - 后端：模型、领域服务、仓储、应用服务
   - 前端：模块化目录、组件、store、service
4. **测试与验证**
   - 单元测试、契约测试、集成测试（参考 `docs/TESTING.md`）
   - 性能/安全验证（如适用）
   - 手动网页端功能测试（补充）
     - 说明：当变更影响 UI、交互或外部集成时，除自动化测试外建议进行短时的人工验证。
     - 手动检查表（最小集）：
       - [ ] 启动后端与前端服务，能正常载入主页面
       - [ ] 登录/登出流程是否正常（包含错误用例）
       - [ ] 关键业务流（示例：创建->编辑->提交）能完成且无 JS 错误
       - [ ] 上传/下载/文件预览在目标浏览器可用
       - [ ] 响应式布局在常用尺寸（手机/平板/桌面）无显著错位
       - [ ] 若涉及外部 API，已在沙箱或凭证环境验证交互
     - 记录：把截图、屏幕录制或复现步骤保存到 `logs/manual-ui/` 并在 PR 描述中引用。
     - 自动化建议：把稳定的手动用例逐步用 Playwright/Cypress 转为 E2E，用 CI 执行。
5. **文档与交付**
   - 更新 spec、API 文档、聚合文档、CHANGELOG
   - 提交 PR 与评审说明（参考 `docs/.github/PULL_REQUEST_TEMPLATE.md`）

## 4. 产出清单
- **代码变更**：后端/前端实现与重构结果
- **测试结果**：测试用例、CI 记录、覆盖报告
- **文档更新**：spec、聚合文档、ADR、API、Release Notes
- **验证记录**：手动验收、UAT、性能或安全检查

## 5. 交接与回顾
- **变更摘要**：对业务与技术影响的总结
- **风险与后续事项**：遗留问题、技术债、下一步建议
- **反馈循环**：向 Integration Agent / Ops Agent 移交契约测试与部署信息
- **回顾记录**：若需要，补充到 `docs/DECISIONS.md` 或团队回顾材料

## 6. 检查表（Checklist）
- [ ] 领域模型与文档一致
- [ ] 不变量有测试覆盖
- [ ] 契约测试通过
- [ ] 安全/权限策略验证
- [ ] 文档与 ADR 已更新
- [ ] CHANGELOG 与发布说明补充
- [ ] 与其他上下文的依赖已确认

## 7. 开始 / 结束：可执行指引（对单一领域）

开始（在 VS Code 中）
1. 新建分支并打开 manifest：
   - git fetch origin
   - git switch -c feat/<context>-<task>
   - 在编辑器中打开并附加：docs/ddd/context_manifests/<context>.manifest.md、docs/ddd/aggregates/<context>.md

2. 运行 dry‑run（生成预览）
   - .venv/bin/python -m agent.runner --context <context> --dry-run
   - 审阅输出（或复制 JSON 到 Copilot Chat 让 Agent 进一步修正）

开发-测试循环（反复直到通过）
1. 生成 -> 审阅：dry‑run 输出后在 Copilot Chat 迭代 prompt 或模板
2. 写入并 commit（当预览满意）
   - .venv/bin/python -m agent.runner --context <context> --branch feat/<context>-<task>
3. 运行测试并收集反馈
   - pytest -q
   - 若失败，将 pytest trace 贴回 Copilot Chat 并请求修复（只返回 files JSON），重复循环

结束（交付）
1. 在 PR 描述中写明：实现范围、测试情况（例如 “3 passed”）、回归风险、后续事项
2. 创建 PR 并请求 reviewer；在合并后删除测试分支
3. 更新上下文文档（aggregates、contexts.md、CHANGELOG）

小提示
- 每次只专注一个小目标（一个聚合或一个用例），避免一次性生成大量文件。
- 将失败的 trace 写入 logs/agent-feedback.txt 并作为 prompt 的 error_context 传给 LLM，有助于自动修复。
- 保持分支命名与 TODO/任务 ID 一致，便于追踪（如 feat/identity-user-123）。

> 建议结合 `docs/agents/` 目录下的其他模板（如 Integration Agent、Ops Agent）共同使用，以形成完整的自动化协作流程。
