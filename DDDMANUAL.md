# DDD Manual

> 更新时间：2025-10-06 22:15 (UTC+08:00)

## 每日启动 Checklist
- **[加载上下文]** 打开 `DDDMANUAL.md`、`DDD.md` 末尾最近会话，确认最新待办与决策。
- **[运行提示词 A]** 打开 `docs/prompts/daily_start.md`，或直接运行 `make daily-start`（调用 `scripts/daily_prompt.sh start`）后将提示词粘贴给助手，生成今日行动计划与验证步骤。
- **[准备环境]** 根据计划检查虚拟环境、依赖、服务是否就绪（如激活 `backend/.venv`、启动前端/后端）。
- **[原文记录计划]** 在对话开始前确定“原文转录”策略：保证每一句用户与助手对话都能完整复制，禁止摘要或遗漏。

## 每日收工 Routine
- **[每日收工提示词 B]** 打开 `docs/prompts/daily_end.md`，或运行 `make daily-end`（调用 `scripts/daily_prompt.sh end`）获取提示词，粘贴给助手后逐条写入本次对话的完整原文、命令和记录，将 `DDD.md` 文末追加更新并同步 `DDDMANUAL.md`（更新时间戳、近期重点、历史变更）。
- **[记录执行结果]** 将执行结果、遇到的问题、解决方案、新的待办项完整写入 `DDD.md`，确保可追溯。
1. [项目蓝图](#项目蓝图)
2. [执行手册](#执行手册)
3. [运维与验收](#运维与验收)
4. [里程碑与待办](#里程碑与待办)
5. [附录](#附录)
---

## 项目蓝图

### 1. 目标与愿景
- 构建一套可由多 Agent 协作的自动化开发、集成、运维体系。
- 确保各上下文（Cart、Communication、Catalog 等）有清晰的边界、契约和测试。

### 2. Bounded Contexts 概览
- 参考 `docs/ddd/contexts.md` 及 `docs/ddd/aggregates/*.md`，确认每个上下文的职责与接口。
- 当前重点上下文：
  - `Cart`：负责采购清单同步、合并、导出逻辑，服务于询价、留言导入场景。
  - `Communication`：负责留言提交、限速、导出流程，提供客户沟通入口。
  - `Catalog`：产品、分类、媒体信息来源上下文，被 Cart / 前端展示组合消费。

---

## 执行手册

### 3. Agent 工作流总览
- `Context Agent`：针对单一上下文的开发与测试，遵循 `docs/agents/CONTEXT_AGENT.md`。
- `Integration Agent`：处理上下文之间的契约测试，例如 `Cart ↔ Communication`，参考 `docs/agents/INTEGRATION_AGENT.md`。
- `Ops Agent`：关注部署、监控和运维操作，参考 `docs/agents/OPS_AGENT.md`。

### 4. 上下文实施步骤
#### 4.1 Cart 上下文
- **状态**：待完成集成验证、自动化测试脚本；已具备 `CartViewSet`、`CartSerializer`、前端 `cart.ts` store。
- **关键文件**：
  - 后端：`backend/cms/views.py`, `backend/cms/serializers.py`, `backend/cms/models.py`
  - 前端：`frontend-app/src/stores/cart.ts`, `docs/modules/spec-frontend-cart.md`
- **自动化脚本 / 命令**：
  - `python manage.py test cms.tests.test_cart_communication`（需先配置虚拟环境）
  - `python scripts/generate_env_doc.py --requirements backend/requirements.txt --doc docs/ENVIRONMENT.md --check`
- **验收标准**：
  - 本地-服务器购物车同步、合并策略符合 `docs/modules/spec-backend-cart.md`
  - 集成验证覆盖留言导入、限速、唯一性约束
- **待办**：完成契约测试运行并记录结果，更新 `docs/ddd/aggregates/cart.md`
- **最新**：2025-10-06 本地运行 `python manage.py test cms.tests.test_cart_communication` 通过；需将结果回写 `docs/ddd/aggregates/cart.md`/`communication.md`

#### 4.2 Communication 上下文
- **状态**：留言限速、导出、用户消息读取已实现；集成测试待补充。
- **关键文件**：
  - 后端：`backend/cms/views.py`, `backend/cms/serializers.py`, `backend/cms/models.py`
  - 文档：`docs/modules/spec-backend-messages.md`, `docs/ddd/aggregates/communication.md`
- **待办**：补充与 Cart 的合同测试结果，完善 `docs/ddd/aggregates/communication.md`
- **最新**：契约测试已在 2025-10-06 执行，等待文档化与前端集成联调

#### 4.3 Catalog 上下文
- **状态**：产品/分类/媒体 API 已实现；前端展示多语言内容；需要持续同步规格与 Storybook 计划。
- **关键文件**：
  - 后端：`backend/cms/models.py` (`Product`, `ProductCategory`, `Media`), `backend/cms/views.py`
  - 文档：`docs/modules/spec-backend-products.md`, `docs/modules/spec-backend-media.md`, `docs/ddd/aggregates/catalog.md`
  - 前端：`frontend-app/src/views/Products.vue`, `frontend-app/src/views/ProductDetail.vue`, `frontend-app/src/services/products.ts`
- **自动化脚本 / 命令**：
  - 媒体上传/校验暂无自动脚本，参考 `spec-backend-media.md` 完成手工验收。
- **待办**：整理产品/媒体 Storybook or demo；将媒体上传安全策略落地至 Ops 手册。
- **最新**：前端新增 `Vitest` 单测（`src/stores/__tests__/cart.spec.ts`、`src/components/__tests__/CartPanel.spec.ts`），后续扩展 Catalog/Communication 场景与集成测试

_其他上下文按需扩展，后续根据 `DDD.md` 的新增内容持续同步。_

### 5. 集成验证流程
- 参考 `docs/agents/INTEGRATION_AGENT.md`，准备验证输入：上下文 manifest、相关测试脚本。
- 执行步骤：
  1. 按 manifest 加载必要文档和代码。
  2. 运行 `backend/cms/tests/test_cart_communication.py`（或对应的契约测试）。
  3. 若环境缺失依赖，先激活 `backend/.venv` 并安装。
  4. 记录测试结果，回写 `docs/ddd/aggregates/cart.md` 与 `docs/ddd/aggregates/communication.md`。

---

## 运维与验收

### 6. CI/CD 流程
- **后端 CI 示例**：`docs/.github/workflows/backend-ci.yml`
  - 触发条件：`push` 到 `main`/`develop` 或 PR。
  - 核心步骤：安装依赖 → 校验 `docs/ENVIRONMENT.md` → `manage.py check` → 测试。
- **触发价值**：统一在干净环境执行依赖同步、Django 检查、测试，及早发现迁移遗漏或环境差异，并自动留存日志记录。
- **日常命令**：
  - `make sync-env-doc` / `make check-env-doc`
  - `python manage.py migrate --noinput`
  - `python manage.py test`

### 7. 运维 / 回滚 / 审计
- 参考 `docs/PLAYBOOKS/`（`backup-restore.md`, `incident-response.md`, `oncall.md`）。
- TODO：将实际部署流程补充到 `docs/OPERATIONS.md` 并在此引用摘要。

---

## 里程碑与待办

### 8. 近期重点
- **Cart ↔ Communication 契约测试**：2025-10-06 已本地通过；待将结果写入 `docs/ddd/aggregates/cart.md`、`communication.md` 并安排集成回归。
- **自动化测试资产**：前端新增 `Vitest` 单测与组件测试；下一阶段补充跨上下文流程与 E2E/集成脚本。
- **API 鉴权文档**：`docs/API.md`、`docs/modules/security-module.md` 已复核 Session+CSRF 流程；持续跟踪后端实现变更。
- **CI 工作流启用**：`.github/workflows/backend-ci.yml` 已迁移；需在 GitHub/`act` 环境验证执行结果并补充前端/集成流水线。
- **Ops/Playbook 细化**：`docs/OPERATIONS.md`、`docs/PLAYBOOKS/release.md` 更新部署/回滚/日常巡检流程；后续扩展 incident/rollback 复盘模板。
- **环境文档同步**：`docs/ENVIRONMENT.md` 已依据 `backend/requirements.txt` 更新为 `Django==4.2.25`、`psycopg2-binary==2.9.9`；保持增量同步。

### 9. 历史变更
- 2025-10-02 00:40：创建 `DDDMANUAL.md`，从 `DDD.md` 中提取结构化信息。
- 2025-10-02 01:11：同步最新会话，补充网站能力速览、CI 触发说明与近期重点。
- 2025-10-02 01:46：新增每日提示词文件与 `scripts/daily_prompt.sh` 脚本，`Makefile` 加入 `daily-start`/`daily-end` 目标以便快速调用。
- 2025-10-02 01:58：同步 `docs/prompts/daily_start.md` 精修内容，保持附录提示词与实际文件一致。
- 2025-10-02 02:02：同步 `docs/prompts/daily_end.md` 精修内容，更新附录提示词与时间戳。
- 2025-10-02 02:07：明确 `DDD.md` 必须保存完整对话原文，更新每日提示词与例行流程，强化“原文转录”步骤。
- 2025-10-06 22:15：更新近期重点、Cart 契约测试状态、前端测试资产、CI 工作流迁移，补充 Ops/Release Playbook 与环境依赖同步记录。

---

## 附录

### A. 术语表
- 参考 `docs/GLOSSARY.md`

### B. 常用命令 / 脚本
- `python scripts/generate_env_doc.py --requirements backend/requirements.txt --doc docs/ENVIRONMENT.md --check`
- `python manage.py test cms.tests.test_cart_communication`

### C. 会话记录索引
- 日志详见 `DDD.md`，按日期追加。

### D. 文档维护流程
- **每日步骤**：
  1. 开发或讨论结束后，将原始对话、决策、疑问追加到 `DDD.md`（保持时间顺序）。
  2. 告知我需要同步的关键点，我将从最新会话中提炼信息，更新 `DDDMANUAL.md` 的相关章节。
  3. 若涉及新上下文/流程，先在 `DDDMANUAL.md` 中创建空白章节，再逐步补充细节。
- **版本标记**：每次更新 `DDDMANUAL.md` 时，刷新顶部时间戳，并在“历史变更”添加摘要。
- **定期复审**：每周（或重要里程碑后）检查手册结构是否需要增补，如测试命令、CI 步骤、Ops 方案等。
- **收工提示**：使用“每日收工提示词 B”整理问答、执行记录，将 `DDD.md` 文末追加更新并同步 `DDDMANUAL.md`（更新时间戳、近期重点、历史变更）。

### E. 每日提示词

#### E.1 每日开工提示词（Prompt A）
来源：`docs/prompts/daily_start.md`

```
你是接手当前自动化开发项目的新 AI 助手，请按以下步骤启动工作：

1. 获取当日上下文
   - 阅读 `DDDMANUAL.md`，掌握项目蓝图、上下文实施步骤与“近期重点”。
   - 查看 `DDD.md` 末尾最近的“会话记录”与“后续工作完整描述（问答记录）”，确认最新决策与待办。
   - 如需深入某 Context，按需打开 `docs/ddd/context_manifests/*.manifest.md` 与对应 `docs/modules/spec-*.md`、代码文件。

2. 对齐当天目标
   - 基于 `DDDMANUAL.md` 的“8. 近期重点”与 `DDD.md` 最新待办，列出今日要推进的工作项、预期产出、需要验证的脚本或测试。
   - 检查是否需准备环境（如激活 `backend/.venv`、安装依赖、启动前端/后端服务）。

3. 输出开工计划
   - 以结构化列表给出今日行动步骤（开发、测试、文档更新、回顾）。
   - 标注每一步所需的关键文件/命令（例如 `python manage.py test cms.tests.test_cart_communication`）。
   - 指明验证手段及成功判据，确保后续能直接执行。

4. 等待我确认后，再逐项执行；执行过程中保持双轨文档策略：实时记录关键信息，准备在收工时写回 `DDD.md` 并同步 `DDDMANUAL.md`。
```

#### E.2 每日收工提示词（Prompt B）
来源：`docs/prompts/daily_end.md`

```
你是负责收尾的 AI 助手，请按以下步骤完成当天总结：

1. 汇总当日对话与动作
   - 回顾本次会话的所有用户提问与你的回答，整理为条理清晰完整详细的问答列表。
   - 详细记录执行的命令、测试结果、文档更新及遇到的问题 / 下一步计划。

2. 更新日志 `DDD.md`
   - 遵循“仅在文末增量追加，不改动既有字符”的约定。
   - 追加内容包含：
     • 会话时间戳与简短标题（使用 `##` 级标题）。
     • “问题 / 回答”或“工作进展 / 下一步 / 状态”等结构化段落。
     • 关键信息引用使用相对路径（如 `docs/...`、`frontend-app/...`）。
   - 若有多组问答，保持 `**问题**`、`**回答**` 的 Markdown 语法。

3. 同步手册 `DDDMANUAL.md`
   - 对照新完成的事项，更新：
     • 对应上下文状态、待办、自动化命令。
     • “8. 近期重点”中已完成事项或新增任务。
     • “9. 历史变更”记录本次更新时间与主要改动。
   - 保持顶部时间戳为当前收工时间（UTC+08:00）。

4. 最终输出
   - 详细说明你写入 `DDD.md` 与更新 `DDDMANUAL.md` 的要点。
   - 列出仍未完成的待办，作为下一工作日提示。

完成上述步骤再结束会话，确保双轨文档始终同步，便于下一位助手用提示词 A 继续推进。
```
