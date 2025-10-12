# Automation Console Evaluation

> 更新时间：2025-10-12 23:09 (UTC+08:00)

## 1. 背景
- 现有每日例行需要人工运行 `make daily-start` / `make daily-end`、激活虚拟环境、执行测试命令、整理 `DDD.md` / `DDDMANUAL.md`。
- 用户希望有统一入口来协调提示词、命令执行、日志上传，减少人为疏漏。

## 2. 目标
- 提供基于 Web（或 TUI）的控制台，封装常用脚本（环境、测试、日志同步）。
- 记录操作轨迹，输出审计日志，便于事后追溯。
- 支持多角色扩展（开发、运营、AI 助手），权限差异明确。

## 3. 核心能力范围
- **提示词调度**：一键获取“每日开工/收工”提示词、约束提醒。
- **环境操作**：封装虚拟环境激活、依赖安装、后台服务启动。
- **测试工作流**：预置契约测试、CI 命令、前端构建命令的快捷入口。
- **日志记录**：将执行结果、截图、终端输出归档到约定目录，支持 Markdown 导出。
- **审计验证**：记录操作者、执行时间、命令摘要、结果状态。

## 4. 候选实现方案
- **方案 A：命令行 TUI**
  - 使用 `Textual`（Python）或 `Rich` 搭建 CLI 界面。
  - 优点：复用现有 Python 环境；易于集成脚本；可实现彩色日志/面板。
  - 风险：需要终端环境；界面交互相对受限。
- **方案 B：Web 控制台**
  - 后端 `FastAPI` + 前端 `Vue`；通过 REST/WS 触发命令并返回日志流。
  - 优点：界面友好、易部署；可与现有前端框架整合；适合多用户。
  - 风险：需额外部署和权限管理；命令执行需沙箱隔离。
- **方案 C：GitHub Actions Workflow Dispatch**
  - 借助自定义 workflow，实现“点击按钮即触发日常流程”。
  - 优点：复用 CI 基础设施；具备日志、权限、审计。
  - 风险：离线时不可用；操作延迟较高；需解决 Secrets 配置与本地资源访问。

## 5. 推荐方向
- Phase 1：先实现 TUI 原型（方案 A），集中封装现有脚本与提示词；整理审计日志生成逻辑。
- Phase 2：评估 Web 控制台（方案 B）可行性，结合身份认证与审计功能。
- Phase 3：与 CI/CD（方案 C）联动，实现远程触发与备份执行。

### Phase 2 更新（2025-10-12）
- **交互式菜单（无外部依赖）**：`python scripts/automation_console.py --menu`
  - 支持命令过滤（`f <kw>`）、分组过滤（`g <Group>`，`gf` 清除）、查看详情（`v <idx>`）、执行命令（`r <idx>`）。
  - 菜单执行时支持**实时日志流**（stdout/stderr 边跑边打印），同时仍写入 `docs/logs/` 并生成审计 JSON（含 `stdout_preview`）。
  - 命令清单支持 `group` 字段用于分组展示（如：Daily、Docs、Backend、Frontend、Frontend E2E）。
 - **审计增强**：新增 `stdout_preview` 字段，便于快速浏览标准输出摘要。

## 6. 后续任务
- 编制操作台需求清单（角色、命令、日志存储、权限）。
- 设计数据模型（操作记录、执行状态、输出快照）。
- 在 `DDD.md` 与 `DDDMANUAL.md` 同步此评估结论及推进计划。
- 原型阶段：选用 `Textual` + Python 脚本集成 `make` 目标与日志输出。

## 6.1 快速开始（TUI）
- 列出命令：
  ```bash
  python scripts/automation_console.py --list
  ```
- 交互式菜单：
  ```bash
  python scripts/automation_console.py --menu
  # 在界面中：
  # f <kw>  过滤关键字
  # g <Group>  按分组过滤（如：g Frontend / g Backend）
  # gf       清除分组过滤
  # v <idx> 查看命令详情
  # r <idx> 执行命令（默认开启审计）
  # 说明：r <idx> 执行时支持实时输出（stdout/stderr）
  # rr      重跑上一次命令
  # s       从审计生成 Markdown 摘要（docs/logs/<date>-<id>.summary.md）
  ```

### 6.2 菜单顶部状态说明
- 显示格式：`[Group=<当前分组>] [Visible=<可见数>/<总数>] [Last=<上次ID> rc=<退出码>]`
- 当没有上一次执行记录时，不显示 `Last=...` 段。

## 7. Phase 1 命令清单（草案）
- **环境与依赖**
  - `source backend/.venv/bin/activate`
  - `pip install -r backend/requirements.txt`
  - `cd frontend-app && npm ci`
- **日常脚本**
  - `make daily-start`
  - `make daily-end`
  - `backend/.venv/bin/python backend/manage.py test`
  - `backend/.venv/bin/python backend/manage.py test cms.tests.test_cart_communication`
  - `backend/.venv/bin/python backend/manage.py test core.tests.LoginAPITestCase`
  - `npm run test -- --run`
  - `npm run build`
- **文档与归档**
  - 追加对话原文至 `DDD.md`
  - 同步 `DDDMANUAL.md` 时间戳、里程碑状态
  - 管理截图文件（`docs/assets/`）与日志归档

## 8. Phase 1 TUI 结构草案
- **布局**
  - 顶部状态栏：日期/时间、当前角色、虚拟环境激活情况。
  - 左侧菜单：`Environment`、`Backend Tests`、`Frontend`、`Docs & Logs`、`Settings`。
  - 主内容区：展示命令卡片（描述、依赖、参数），支持多选执行。
  - 底部日志窗：实时输出 stdout/stderr，提供清屏、保存、复制功能。
- **交互流程**
  1. 选择菜单分类，浏览命令清单。
  2. 选中命令并配置参数（如环境变量、目标模块）。
  3. 点击“Run”后串行执行，日志窗显示进度与结果。
  4. 执行完成后，可一键保存输出到 `docs/logs/YYYYMMDD.md`。
- **审计日志字段**
  - `timestamp`、`operator`、`commands[]`、`status`、`duration`、`output_path`。
- **技术要点**
  - UI：`Textual` 布局（Header + Sidebar + Content + Footer）。
  - 命令执行：`asyncio.create_subprocess_exec` 捕获输出，支持实时刷新。
  - 配置：使用 `yaml`/`toml` 定义命令元数据，便于扩展。
  - 日志：将 stdout/stderr 持久化至 `docs/logs/` 并追加审计记录。

## 9. Phase 1 命令元数据 Schema（草案）
- **字段**：`id`、`name`、`group`、`desc`、`cmd[]`、`cwd`、`env{}`、`requires[]`、`outputs[]`、`audit{}`。
- **示例（YAML）**：

```yaml
- id: backend-check
  name: Django check
  group: Backend
  desc: Run django system check
  cmd: ["python", "manage.py", "check"]
  cwd: backend
  env:
    DJANGO_SETTINGS_MODULE: backend.settings
    DATABASE_URL: ${DATABASE_URL}
  requires: ["venv:backend/.venv"]
  outputs:
    - path: docs/logs/{{date}}-backend-check.log
      capture: stdout
  audit:
    enabled: true
    redact_env: ["DATABASE_URL"]
```

## 10. 审计日志示例（Markdown）
```markdown
## 2025-10-12 15:05 — backend-check
- operator: mini
- commands:
  - backend/.venv/bin/python backend/manage.py check
- status: success
- duration: 3.2s
- output_path: docs/logs/2025-10-12-backend-check.log
```

## 11. 后续行动（Phase 1）
- **命令清单**：在 `docs/automation-console.commands.yaml` 草拟 10 个高频命令（环境、后端检查/测试、前端 lint/test/build、日志归档）。
- **TUI 载入**：原型读取 YAML 渲染命令卡片；参数（env/cwd）可编辑，运行后将输出写入 `docs/logs/`。
- **审计记录**：实现 JSON/Markdown 双写；字段含 `timestamp`、`operator`、`commands[]`、`status`、`duration`、`output_path`。
- **验证清单**：先打通 3 个命令作为试点：`make daily-start`、`backend/.venv/bin/python backend/manage.py check`、`cd frontend-app && npm run test -- --run`。
