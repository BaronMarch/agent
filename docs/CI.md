# Continuous Integration Workflows

> 更新时间：2025-10-12 22:05 (UTC+08:00)

## 1. 概览
- 仓库当前启用三条 GitHub Actions 工作流：后端基线、前端构建与集成流水线。
- 触发条件涵盖 `main`、`develop` 分支的 push 以及对应分支的 Pull Request。
- 所有工作流定义位于 `/.github/workflows/`，可在 PR 页面查看执行日志。

## 2. 工作流明细
- **Backend CI**（`backend-ci.yml`）
  - 步骤：安装依赖 → 生成环境文档（检查模式）→ `python manage.py check` → `migrate --noinput` → `python manage.py test`。
  - Gate：使用 `dorny/paths-filter@v3`，仅当 `backend/requirements.txt` 变更时才执行“环境文档（检查模式）”。
  - 服务：PostgreSQL 16（数据库名 `linden`，用户 `linden`）。
  - 关键变量：`DATABASE_URL=postgres://linden:linden@localhost:5432/linden`。
- **Frontend CI**（`frontend-ci.yml`，2025-10-10 新增）
  - 步骤：`npm ci` → `npx eslint .` → `npm run test -- --run`（Vitest）→ `npm run build` → 上传 `frontend-app/dist` 产物。
  - Node 版本：`20`，启用 npm 缓存。
  - 环境：在“Run unit tests/Build”步骤注入 `SASS_SILENCE_DEPRECATIONS="*"`，静默 Dart Sass legacy JS API 弃用提示。
  - E2E：新增 Playwright 任务（`e2e` Job），执行 `npx playwright install --with-deps` → `npm run test:e2e`，并上传 `playwright-report` 为构件。
  - 触发：支持 `workflow_dispatch` 手动触发，以及针对 `frontend-app/**` 变更的 `push`/`pull_request`。
- **Integration CI**（`integration-ci.yml`，2025-10-10 新增）
  - 前端 Job：`npm ci` → `npm run build`。
    - 环境：在“Build”步骤注入 `SASS_SILENCE_DEPRECATIONS="*"`。
  - 后端 Job（依赖前端完成）：PostgreSQL 16 → `python manage.py check --fail-level WARNING` → `makemigrations --check --dry-run` → `migrate --noinput` → `python manage.py test`。
  - 环境变量：`DATABASE_URL`、`DJANGO_SECRET_KEY=dummy`、`DJANGO_DEBUG=false`。

## 3. 本地验证指引
- **使用 `act`（推荐）**
  1. 安装 `act`：`brew install act`。
  2. 在仓库根目录运行：
     ```bash
     act pull_request --job backend-tests
     act pull_request --job build-test
     act pull_request --job backend
     ```
     根据需要选择具体 Job；首次运行需下载相应 Runner 镜像。
  3. 如需自定义 Secrets/变量，创建 `.secrets` 或在命令行追加 `-s KEY=VALUE`。
- **手动复现关键命令**
  - 后端：`backend/.venv/bin/python backend/manage.py test`（或在激活虚拟环境后运行 `python manage.py test`）。
  - 前端：`cd frontend-app && npm run test -- --run`、`npm run build`。
  - 集成：开启本地 PostgreSQL 并设置 `DATABASE_URL` 后执行上述命令链。

## 4. 维护流程
- 更新依赖或命令后，同步修改对应 workflow，并在 `DDD.md` 记录差异报告。
- 每次新增/修改 workflow，需：
  1. 在 PR 描述中列出新增步骤与验证方式。
  2. 在合并前通过 `act` 或 GitHub Actions 实跑确认成功。
  3. 在 `DDDMANUAL.md` 的“里程碑与待办”中更新状态。
- 若流水线新增 Artefact 或环境变量，记得在 `docs/CI.md` 补充说明，保证团队查阅易用。
 - 在 PR 评论中附“Checks”页面的运行截图或链接，并在 `docs/pr-draft-2025-10-10-ci-docs.md` 的 `Follow-ups` 同步记录与时间戳，保持审计可追溯。
