# DDD Manual

> 更新时间：2025-10-13 18:07 (UTC+08:00)

## 每日启动 Checklist
 - **[加载上下文]** 打开 `DDDMANUAL.md`、`DDD.md` 末尾最近会话，确认最新待办与决策。
 - **[运行提示词 A]** 打开 `docs/prompts/daily_start.md`，或直接运行 `make daily-start`（调用 `scripts/daily_prompt.sh start`）后将提示词粘贴给助手，生成今日行动计划与验证步骤。亦可使用 `make dsc` 一键复制提示词到剪贴板（等价于 `./scripts/daily_prompt.sh start --copy`）。
 - **[准备环境]** 根据计划检查虚拟环境、依赖、服务是否就绪（如激活 `backend/.venv`、启动前端/后端）。如虚拟环境已存在，直接执行 `source backend/.venv/bin/activate` 并在依赖更新时运行 `pip install -r backend/requirements.txt`。
- **[原文记录计划]** 在对话开始前确定“原文转录”策略：保证每一句用户与助手对话都能完整复制，禁止摘要或遗漏。

## 每日收工 Routine
 - **[每日收工提示词 B]** 打开 `docs/prompts/daily_end.md`，或运行 `make daily-end`（调用 `scripts/daily_prompt.sh end`）获取提示词，粘贴给助手后逐条写入本次对话的完整原文、命令和记录，将 `DDD.md` 文末追加更新并同步 `DDDMANUAL.md`（更新时间戳、近期重点、历史变更）。亦可使用 `make dec` 一键复制提示词（等价于 `./scripts/daily_prompt.sh end --copy`）。
 - **[记录执行结果]** 将执行结果、遇到的问题、解决方案、新的待办项完整写入 `DDD.md`，确保可追溯。
 - **[同日分段编号]** 如当日新增多段会话记录，在 `DDD.md` 中使用 `## <日期> 对话 #<序号>` 标题格式区分多个上下文。
 - **[前向滚动归档]** 自 2025-10-13 起，原文转录写入 `docs/logs/YYYY/YYYY-MM-DD-#K.md`；`DDD.md` 作为“索引 + 最近 N 天全文（默认 N=5）”，历史段落通过索引链接访问（UTC+08:00）。

1. [项目蓝图](#项目蓝图)
2. [执行手册](#执行手册)
3. [运维与验收](#运维与验收)
4. [里程碑与待办](#里程碑与待办)
5. [附录](#附录)
{{ ... }}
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
  - `Content`：管理 CMS 页面、关于我们区块、联系信息，多语言展示依赖 `docs/ddd/aggregates/content.md`。
  - `Media`：提供媒体上传、元数据与安全策略，支撑 Catalog 与 Content 引用。
  - `Identity`：统一 Session+CSRF 鉴权、资料更新与权限控制，是所有上下文的共享依赖。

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
- **状态**：留言限速、导出、用户消息读取已实现；契约测试结果已整理，仍需持续联调与截图补充。
- **关键文件**：
  - 后端：`backend/cms/views.py`, `backend/cms/serializers.py`, `backend/cms/models.py`
  - 文档：`docs/modules/spec-backend-messages.md`, `docs/ddd/aggregates/communication.md`
- **自动化脚本 / 命令**：
  - `./.venv/bin/python manage.py test cms.tests.test_cart_communication`
  - `./.venv/bin/python manage.py test cms.tests.test_messages_api`
- **待办**：
  - 在 `docs/ddd/aggregates/communication.md` 附上 2025-10-09 契约测试截图与步骤。
  - 根据新版测试，持续维护限速开关文档与 `.env` 配置说明。
- **最新**：2025-10-09 已将 Cart ↔ Communication 契约测试记录写入 `docs/ddd/aggregates/communication.md`；`backend/cms/tests/test_messages_api.py` 支持 `@override_settings(ENABLE_RATE_LIMITING=True)` 并校验限速错误文案。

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

#### 4.4 Content 上下文
- **状态**：审批流、权限、缓存刷新已落地；前台公开接口仅暴露已发布内容，后台通过 `Admin*ViewSet` 执行业务工作流。
- **关键文件**：
  - 后端：`backend/cms/models.py`（审批字段、`ContentAuditLog`）、`backend/cms/services/content.py`、`backend/cms/events.py`、`backend/cms/signals.py`、`backend/cms/views.py`（`PageViewSet`/`AdminPageViewSet` 等）、`backend/cms/permissions.py`。
  - 文档：`docs/modules/spec-backend-pages.md`, `docs/modules/spec-frontend-about.md`, `docs/modules/spec-frontend-contact.md`, `docs/ddd/aggregates/content.md`
  - 前端：`frontend-app/src/views/About.vue`, `frontend-app/src/views/Contact.vue`, `frontend-app/src/services/api.ts`
- **自动化脚本 / 命令**：
  - `./.venv/bin/python manage.py migrate`
  - `./.venv/bin/python manage.py test cms.tests.test_content_workflow`
- **待办**：
  - 前端管理界面接入 `/api/admin/pages|about|contact-info/` 审批与发布接口。
  - 为 `About`、`ContactInfo` 增补更多工作流测试与缓存命中监控。
- **最新**：审批字段与事件信号完成实现；`docs/ddd/aggregates/content.md` 已更新发布流程、缓存策略、测试清单。

#### 4.7 CI 支撑
- **流程梳理**：`backend-ci.yml` 顺序为依赖安装 → 环境文档校验 → `manage.py check` → `manage.py migrate --noinput` → `manage.py test`（使用 PostgreSQL 服务）。
- **Gate**：`backend-ci.yml` 使用 `dorny/paths-filter@v3`，仅当 `backend/requirements.txt` 变更时执行“环境文档校验（--check）”。
- **本地彩排结果**：复跑后 `generate_env_doc`、`manage.py check`、`manage.py migrate`、`manage.py test` 全部通过（13 tests）。
- **修复要点**：拆分 `backend/cms/tests/test_messages_api.py`、更新 `cms/services/__init__.py` 惰性导入并在需要时调用 `django.setup()`。
- **注意事项**：如增强留言校验/限速需同步更新测试断言与文档；CI 命令保持 `python manage.py test`。
- **前端链路验证（2025-10-11）**：`npm run lint`（ESLint v8）、`npm run build`（Vite 产出，含 Sass legacy API 警告待跟进）、`npm run test -- --run`（Vitest 通过，Element Plus 输入 `size="small"` 告警可忽略）。
- **Sass 静默（2025-10-12）**：前端 CI（`frontend-ci.yml`）的“Run unit tests/Build”与集成 CI（`integration-ci.yml`）的“Build”步骤注入 `SASS_SILENCE_DEPRECATIONS="*"`，对齐本地与 CI 输出。
- **CI 复跑结果（2025-10-11 14:50）**：GitHub PR 上 `Backend CI`（`python manage.py check/migrate/test`）、`Frontend CI`（`npm ci && npm run build`）、`Integration CI`（含 Django check/migrations/test）全部绿勾；Workflow `PYTHONPATH` 统一为 `${{ github.workspace }}` 解决模块导入错误。
- **前端测试告警处理（2025-10-11 15:04）**：`frontend-app/src/components/__tests__/CartPanel.spec.ts` 自定义 `el-input` stub，手动转发 `size` 等属性；`npm run lint`、`npm run test -- --run` 无警告，仅剩 Sass legacy API 提示。
- **日终收尾（2025-10-11 15:14）**：`DDD.md` 追加对话 #2 全量原文；提醒在 PR 评论附 CI 结果、后续关注 TypeScript 版本提示与 Sass legacy API。

#### 4.8 Git 工作流
- **适用场景**：在 `daily/<date>-<desc>` 分支上整理提交、生成 PR、打标签。命令默认于仓库根目录执行。
- **准备步骤**：
  1. 移除本地数据库追踪：`git rm --cached db.sqlite3`。
  2. 安装缺失依赖：`backend/.venv/bin/pip install requests`。
- **提交分组**：
  - 业务/测试：
    ```bash
    git add backend/cms/apps.py backend/cms/models.py backend/cms/serializers.py backend/cms/views.py \
            backend/cms/permissions.py backend/cms/services/__init__.py backend/cms/services/content.py \
            backend/cms/signals.py backend/cms/events.py backend/cms/tests/test_messages_api.py \
            backend/cms/tests/test_content_workflow.py backend/cms/migrations/0015_about_approved_by_about_archived_at_and_more.py \
            backend/cms/migrations/0016_contactinfo_approved_by_contactinfo_archived_at_and_more.py backend/urls.py
    git commit -m "feat: align CMS workflow services and tests"
    ```
  - 文档/配置：
    ```bash
    git add DDD.md DDDMANUAL.md docs/ddd/aggregates/cart.md docs/ddd/aggregates/communication.md \
            docs/ddd/aggregates/content.md docs/modules/spec-backend-messages.md .gitignore
    git commit -m "docs: capture CI rerun and rate limit guidance"
    ```
- **验证命令**：
  ```bash
  backend/.venv/bin/python scripts/generate_env_doc.py --requirements backend/requirements.txt --doc docs/ENVIRONMENT.md --check
  backend/.venv/bin/python backend/manage.py check
  backend/.venv/bin/python backend/manage.py test
  ```
- **推送与 PR**：
  ```bash
  git push -u origin daily/2025-10-10-ci-docs
  ```
  在远端创建 PR，附测试结果与文档更新说明；审核通过后使用 “Squash and merge”。
- **合并后处理**：
  ```bash
  git switch main
  git pull origin main
  git tag -a v2025.10.10 -m "CI fix + docs updates"
  git push origin v2025.10.10
  git branch -d daily/2025-10-10-ci-docs
  ```

#### 4.5 Media 上下文
- **状态**：媒体上传/过滤/删除 API 可用；对象存储、病毒扫描与统计尚在规划阶段。
- **关键文件**：
  - 后端：`backend/cms/views.py` (`MediaViewSet`), `backend/cms/models.py`
  - 文档：`docs/modules/spec-backend-media.md`, `docs/modules/spec-frontend-media.md`, `docs/ddd/aggregates/media.md`
  - 前端：`frontend-app/src/services/media.ts`
- **待办**：引入对象存储适配层与 `MediaUploadService` 领域服务；补齐媒体使用记录与清理任务。
- **最新**：聚合规格增加 `MediaUploadService`、`MediaDuplicateCheckService`，明确上传白名单与统计需求。

#### 4.6 Identity 上下文
- **状态**：Session+CSRF 登录、注册、资料更新 API 已实现；用户名修改频率限制已落地。
- **关键文件**：
  - 后端：`backend/core/views.py` (`UserViewSet`), `backend/core/models.py`
  - 文档：`docs/modules/spec-frontend-auth.md`, `docs/modules/security-module.md`, `docs/ddd/aggregates/identity.md`
  - 前端：`frontend-app/src/services/auth.ts`, `frontend-app/src/stores/auth.ts`, `frontend-app/src/services/api.ts`
- **待办**：恢复 CSRF 校验并结合前端令牌；扩展角色/权限矩阵与安全测试。
- **最新**：`docs/ddd/aggregates/identity.md` 记录 `AuthenticationService`、`SessionService`，待将登录失败速率限制与审计落地。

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

- **Content 上下文改造（完成）**：审批流、缓存刷新、权限收紧已落地；待跟进前端后台 UI 与更多工作流测试。
- **Cart ↔ Communication 契约测试文档化（完成）**：`docs/ddd/aggregates/cart.md`、`docs/ddd/aggregates/communication.md` 已嵌入 `docs/assets/cart-communication-contract-20251010.png`，同步记录 2025-10-10 契约测试复跑命令与输出。
- **后端 CI 流程复盘（进行中）**：命令串已重新通过；`DDD.md` 新增“CI 差异报告（2025-10-10 更新）”；2025-10-10 新增 `frontend-ci.yml`、`integration-ci.yml`，详情见 `docs/CI.md`；需跟踪限速/垃圾过滤策略调整，GitHub PR 将作为工作流验证路径。
- **CI 修复推进（进行中，2025-10-11）**：已修正 `.github/workflows/backend-ci.yml`/`integration-ci.yml` 的 `PYTHONPATH`，前端 `npm run lint`、`npm run build`、`npm run test -- --run` 本地通过；待更新 `docs/pr-draft-2025-10-10-ci-docs.md`、整理 Vue 警告及推送 `daily/2025-10-11-ci-validation` 复跑 PR CI。
- **CI 复跑确认（完成，2025-10-11 14:50）**：三条工作流在 PR 中全部通过；已在 `DDD.md`、`docs/pr-draft-2025-10-10-ci-docs.md` 记录结果，后续关注 Element Plus 警告。
- **Element Plus 警告清理（完成，2025-10-11 15:04）**：更新 CartPanel 测试 stub，移除 `size="small"` Vue warn；文档与测试命令已记录。
- **日终收尾（完成，2025-10-11 15:14）**：会话原文追加至 `DDD.md`；`DDDMANUAL.md`、`docs/pr-draft-2025-10-10-ci-docs.md` 同步收尾提示与后续待办。
- **登录 API 测试账号（完成）**：`backend/core/tests.py::LoginAPITestCase` 自动创建 `test_login_user` 并覆盖成功/失败；若脚本 `test_login.py` 需实测，可复用该账号或在本地数据库创建同名用户。
- **留言限速验证（完成）**：`ENABLE_RATE_LIMITING=True` 运行 `cms.tests.test_messages_api` 通过，结果已写入 `docs/modules/spec-backend-messages.md`。
- **CI 流水线扩展**：在 `.github/workflows/` 规划前端构建、契约测试与集成验证，结合每日 Git 流程使用。
- **CI 流水线扩展（进行中）**：新增 `frontend-ci.yml`、`integration-ci.yml`；`docs/CI.md` 已列使用/验证指引。2025-10-11 确认改以 GitHub PR 模式触发全部 workflow，并在 PR 模板中引用执行结果。
- **自动化操作台评估（进行中）**：已新增 `docs/automation-console.md`，整理目标、范围、备选方案；Phase 1 待完成任务：
  - 收集/整理操作命令清单（`make daily-start`、后台服务、测试等）。
  - 设计 TUI 原型流程（屏幕、菜单、日志窗）。
  - 定义审计日志格式（操作者、时间、命令、结果）。
  - 评估依赖库（如 `Textual`）与集成策略。
 - **CI 主版本统一（完成，2025-10-12）**：统一 CI PostgreSQL 为 16，更新 `/.github/workflows/backend-ci.yml`，同步 `docs/CI.md` 与 `docs/pr-draft-2025-10-10-ci-docs.md`。
 - **自动化命令清单（完成，2025-10-12）**：新增 `docs/automation-console.commands.yaml`，整理 10 个高频命令；`docs/automation-console.md` 追加命令元数据 Schema 与审计示例。
- **Git 提交流程模板**：推广 `daily/<date>-<desc>` 分支 + PR + tag 的流程，作为日常工作标准。

### 9. 历史变更
- 2025-10-02 00:40：创建 `DDDMANUAL.md`，从 `DDD.md` 中提取结构化信息。
- 2025-10-02 01:11：同步最新会话，补充网站能力速览、CI 触发说明与近期重点。
- 2025-10-02 01:46：新增每日提示词文件与 `scripts/daily_prompt.sh` 脚本，`Makefile` 加入 `daily-start`/`daily-end` 目标以便快速调用。
- 2025-10-02 01:58：同步 `docs/prompts/daily_start.md` 精修内容，保持附录提示词与实际文件一致。
- 2025-10-02 02:02：同步 `docs/prompts/daily_end.md` 精修内容，更新附录提示词与时间戳。
- 2025-10-02 02:07：明确 `DDD.md` 必须保存完整对话原文，更新每日提示词与例行流程，强化“原文转录”步骤。
- 2025-10-06 22:15：更新近期重点、Cart 契约测试状态、前端测试资产、CI 工作流迁移，补充 Ops/Release Playbook 与环境依赖同步记录。
- 2025-10-09 16:09：整理 `DDD.md` 会话结构，统一“执行记录 / 总结”与“原文记录确认”段落。
- 2025-10-09 18:38：同步 `Content`、`Media`、`Identity` 上下文概览，扩充项目蓝图。
- 2025-10-09 23:29：完成 Cart ↔ Communication 契约测试记录，更新相关聚合文档与命令清单。
- 2025-10-09 23:52：复跑后端 CI，全量测试通过并记录修复细节。
- 2025-10-10 01:32：记录 Git 提交流程模板、限速测试开关、差异报告后续行动，并在 `DDD.md` 文末追加日终日志。
- 2025-10-10 21:03：补充契约测试截图说明、留言限速与登录测试验证记录，更新“近期重点”进度。
- 2025-10-10 21:27：完成契约测试截图嵌入、更新 `DDD.md` 契约测试复跑命令及 `DDDMANUAL.md` 时间戳/里程碑状态。
- 2025-10-10 21:52：记录 CI 新工作流、`docs/CI.md`、自动化操作台评估，更新“近期重点”条目状态。
- 2025-10-11 00:40：追加日终收工记录，确认 `act` 暂未安装、需后续验证工作流，并同步自动化操作台 Phase 1 任务清单。
- 2025-10-11 01:38：更新 CI 验证策略为“仅通过 PR 实跑”，记录 `DDD.md` 最新对话、命令与待办，保持双轨同步。
- 2025-10-11 14:10：记录 CI 修复（后端 PYTHONPATH、前端 ESLint/TS 修复、`npm run lint/build/test` 验证）并更新 PR 草稿 `docs/pr-draft-2025-10-10-ci-docs.md`。
- 2025-10-11 14:52：追加 GitHub Actions 复跑成功记录，注明 `PYTHONPATH=${{ github.workspace }}` 调整及三条 workflow 全绿。
 - 2025-10-11 15:14：总结 Element Plus 警告清理、CI 收尾及后续提醒；确认 `DDD.md` 对话 #2 已记录原文。
  - 2025-10-12 15:31：统一 CI PostgreSQL 至 16（`backend-ci.yml`）、更新 `docs/CI.md` 与 `docs/pr-draft-2025-10-10-ci-docs.md`；新增 `docs/automation-console.commands.yaml` 并补充 `docs/automation-console.md`；记录本地后端/前端验证结果。
 - 2025-10-13 10:41：同步 `docs/prompts/daily_start.md`、`docs/prompts/daily_end.md` 增强；新增 `.github/pull_request_template.md`，对齐 PR 规范与 CI 链接记录。
 - 2025-10-13 13:52：增强 PR 模板与 prompts 已合入（PR#11）；`DDD.md` 追加 PR/Checks/合并提交回填；启动 Frontend CI 修复（扩展 `frontend-app/.eslintignore`/`.gitignore` 忽略产物，准备提交 PR 复跑）。
 - 2025-10-13 14:00：更新手册时间戳至当前会话时间；记录历史变更：增强 PR 模板与 prompts、启动 Frontend CI 修复。
 - 2025-10-13 17:46：启用“日志前向滚动归档”（默认保留 N=5 天）；为后端测试添加领域标签并新增 Catalog/Media 最小 API 用例以支持按领域独立测试。

---

## 附录

{{ ... }}
- 参考 `docs/GLOSSARY.md`

### B. 常用命令 / 脚本
- `python scripts/generate_env_doc.py --requirements backend/requirements.txt --doc docs/ENVIRONMENT.md --check`
-- `backend/.venv/bin/python backend/manage.py test cms.tests.test_cart_communication`

### C. 会话记录索引
- 日志详见 `DDD.md`，按日期追加。

### D. 文档维护流程
- **每日步骤**：
  1. 开发或讨论结束后，将原始对话、决策、疑问追加到 `DDD.md`（保持时间顺序）。
  2. 告知我需要同步的关键点，我将从最新会话中提炼信息，更新 `DDDMANUAL.md` 的相关章节。
  3. 若涉及新上下文/流程，先在 `DDDMANUAL.md` 中创建空白章节，再逐步补充细节。
- **版本标记**：每次更新 `DDDMANUAL.md` 时，刷新顶部时间戳，并在“历史变更”添加摘要。
- **前向滚动归档**：原文转录写入 `docs/logs/YYYY/YYYY-MM-DD-#K.md`；`DDD.md` 仅保留“索引 + 最近 N 天（N=5）”。同日多会话以 `#1/#2/...` 编号；引用使用相对路径。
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
