# v0.1.0 — CI 全绿 · 前端体积优化 · 自动化操作台

发布日期：2025-10-12 (UTC+08:00)

## 亮点
- 前端构建与体积优化：按需引入 Element Plus，新增 `unplugin-icons`，分离 `vue-vendor`/`element-plus`/`axios-lodash` 等 chunk。
- CI 稳定性与可复现：新增/修复 Backend、Frontend、Integration 三条工作流；统一 PostgreSQL 16；前端 CI/集成 CI 注入 `SASS_SILENCE_DEPRECATIONS="*"`，静默 Sass 弃用提示。
- 自动化操作台（Phase 1/2）：脚本加载器 + 交互式菜单（`--menu`），统一命令入口与审计输出（含 `stdout_preview`）。

## 变更摘要
- CI 流程
  - `/.github/workflows/backend-ci.yml`：增加 `dorny/paths-filter@v3` gate，仅当 `backend/requirements.txt` 变更时生成环境文档（检查模式）。
  - `/.github/workflows/frontend-ci.yml`、`/.github/workflows/integration-ci.yml`：测试/构建步骤注入 `SASS_SILENCE_DEPRECATIONS="*"`。
  - 统一数据库版本至 PostgreSQL 16。
- 前端
  - `vite.config.ts`：启用 `unplugin-vue-components` 声明文件输出（`src/components.d.ts`）；整合 `unplugin-icons`（ep 集合）。
  - 图标迁移：移除 `@element-plus/icons-vue`，统一使用 `i-ep-*` 自动组件（多处组件与页面已迁移）。
  - 构建拆分：`vue-vendor`、`element-plus`、`axios-lodash` 手工分 chunk。
- 自动化
  - `scripts/automation_console.py`：Phase 1 加载器；Phase 2 新增 `--menu` 交互模式与 `stdout_preview` 审计字段。
  - `docs/automation-console.md`：补充 Phase 2 使用说明与快速开始。

## 指标
- 前端产物（Vite 5，Vue 3.5）
  - `element-plus` chunk ≈ 334 kB (gzip ~109 kB)
  - `vue-vendor` chunk ≈ 159 kB (gzip ~59 kB)
  - 其余页面与业务 chunk < 30 kB（详见构建日志）
- 测试与检查
  - Backend：`python manage.py check` + `test` 通过（15 tests）。
  - Frontend：Vitest 无错误；Sass 弃用提示已静默于 CI。

## CI 状态
- PR Checks: https://github.com/BaronMarch/lindencli/pull/1/checks
- Actions: https://github.com/BaronMarch/lindencli/actions

## 升级与兼容性
- Node 20、Vite 5、TypeScript ~5.5。
- 若本地运行 E2E（Playwright），首次需安装浏览器：`npx playwright install`。
- Sass 弃用提示已静默，后续若迁移至 Dart Sass 2.0，需要替换 legacy JS API。

## 下一步
- 自动化操作台 Phase 2：完善 TUI（筛选、分组、实时日志）与命令编排；评估 Web 控制台原型。
- E2E：补充登录/产品/购物车/留言/i18n 切换的最小 happy-path，并可选接入 CI。
- 资源优化：进一步压缩图标与图片（webp/avif），评估路由预取与缓存策略。
