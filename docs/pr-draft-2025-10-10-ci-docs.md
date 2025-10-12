# PR Draft: CI Workflow Expansion & Documentation Sync

## Summary
- 新增 GitHub Actions 工作流：`frontend-ci.yml`、`integration-ci.yml`，覆盖前端构建、Vitest 测试以及 PostgreSQL 支持的后端检查链路。
- 更新 CI 文档：创建 `docs/CI.md`，列出三条工作流的步骤、关键变量及本地验证指引。
- 扩充自动化操作台规划：`docs/automation-console.md` 增补 Phase 1 命令清单与 TUI 结构草案，指导后续原型设计。
- 同步领域文档：`docs/ddd/aggregates/cart.md`、`docs/ddd/aggregates/communication.md` 嵌入 2025-10-10 契约测试截图；`DDD.md`、`DDDMANUAL.md` 记录最新测试与 CI 扩展信息。
- 追加 CI 修复：`.github/workflows/backend-ci.yml`、`integration-ci.yml` 统一 `PYTHONPATH=.`，并在前端新增 `.eslintrc.cjs`、`.eslintignore`；`frontend-app/package.json` 降级到 `eslint@^8.57.1`、`@typescript-eslint@^7.18.0`。
- TypeScript 对齐：更新 `frontend-app/src/services/products.ts`、`src/services/auth.ts`、`src/stores/auth.ts`、`src/views/ProductDetail.vue`、`src/views/user/*`，解决缺失字段与未使用导入。
- 清理前端警告：更新 `frontend-app/src/components/__tests__/CartPanel.spec.ts` stub 以转发 `size`/`modelValue` 属性，移除 Element Plus `size="small"` 警告；`npm run lint`、`npm run test -- --run` 均通过，仅保留 Sass legacy API 提示。
 - 统一数据库版本：CI 工作流后端与集成链路均使用 PostgreSQL 16（消除 PG15/PG16 差异）。

## Testing
- `backend/.venv/bin/python backend/manage.py test cms.tests.test_cart_communication`
- `backend/.venv/bin/python backend/manage.py test core.tests.LoginAPITestCase`
- `ENABLE_RATE_LIMITING=True .venv/bin/python manage.py test cms.tests.test_messages_api`
- GitHub Actions 未实跑：本地缺少 `act`，计划通过安装 `act` 或在 PR 打开后验证。
- `backend/.venv/bin/python backend/manage.py check`
- `cd frontend-app && npm run lint`
- `cd frontend-app && npm run build`
- `cd frontend-app && npm run test -- --run`
- GitHub Actions 复跑（2025-10-11 14:50 UTC+8）：`Backend CI`、`Frontend CI`、`Integration CI` 全部绿勾；后端链路 `python manage.py check/migrate/test`、前端 `npm run build` 与集成检查均成功。

### Local Verification (2025-10-12 UTC+8)
- Backend: `python manage.py check` → System check identified no issues (0 silenced). Note: urllib3 NotOpenSSLWarning（LibreSSL），不影响结果。
- Backend: `python manage.py test` → Found 15 tests; Ran 15 tests in ~1.69s; OK。
- Frontend: `npm run lint` → 通过；提示 TypeScript 5.8.3 超出 @typescript-eslint 支持范围（警告）。
- Frontend: `npm run test -- --run` → 2 files, 4 tests passed；Sass legacy JS API 弃用提示（Deprecation）。
- Frontend: `npm run build` → 构建成功；存在 Sass legacy JS API 弃用提示与部分 chunk > 500 kB 的警告（建议后续按需拆分）。

## Documentation
- `docs/CI.md`
- `docs/automation-console.md`
- `docs/ddd/aggregates/cart.md`
- `docs/ddd/aggregates/communication.md`
- `DDD.md`
- `DDDMANUAL.md`
- `frontend-app/.eslintrc.cjs`
- `frontend-app/.eslintignore`
- `frontend-app/package.json`
- `frontend-app/src/services/products.ts`
- `frontend-app/src/services/auth.ts`
- `frontend-app/src/stores/auth.ts`
- `frontend-app/src/views/ProductDetail.vue`
- `frontend-app/src/views/user/MessageList.vue`
- `frontend-app/src/views/user/TestMessages.vue`
- `frontend-app/src/components/CartPanel.vue`
- `frontend-app/src/stores/__tests__/cart.spec.ts`

## Follow-ups
- 通过 GitHub PR 持续触发 `Backend CI`、`Frontend CI`、`Integration CI`，将最新运行结果与截图同步到本草稿与 PR 评论。
- 按 `docs/automation-console.md` Phase 1 清单推进命令封装、TUI 原型设计与审计日志格式细化，准备后续实现。
- 规划 TypeScript 版本兼容与 Sass legacy API 升级，保持 `npm run lint`、`npm run test -- --run` 无新增警告。
- 若新增 CI 配置调整，补充验证命令与输出到本文档、`DDD.md` 与 `DDDMANUAL.md`。

---

### Automation Console Runs (2025-10-12 UTC+8)
- backend-check → rc=0 → logs: `docs/logs/2025-10-12-backend-check.log`（审计 JSON 已生成）
- backend-test-all → rc=0 → 15 tests OK → logs: `docs/logs/2025-10-12-backend-tests.log`
- frontend-lint → rc=0 → logs: `docs/logs/2025-10-12-frontend-lint.log`
- frontend-test → rc=0 → logs: `docs/logs/2025-10-12-frontend-test.log`
- frontend-build → rc=0 → logs: `docs/logs/2025-10-12-frontend-build.log`

Notes:
- 添加 `SASS_SILENCE_DEPRECATIONS="*"` 至 `frontend-test` 与 `frontend-build` 的环境，静默 Dart Sass legacy JS API 弃用提示（不影响构建/测试结果）。
- 修正 `DJANGO_SETTINGS_MODULE=settings`（`cwd: backend`）确保后端命令可执行。

### Frontend Bundle Optimization (2025-10-12 UTC+8)
- 按需引入 Element Plus：`unplugin-vue-components` + `ElementPlusResolver({ importStyle: 'css' })`。
- 移除全量 `element-plus` 插件与“注册全部图标”，图标在使用处显式导入。
- `i18n` 动态加载：仅按当前语言按需导入消息，避免打包所有语言。
- `vite.config.ts`：保留 `manualChunks` 拆分；Vitest 关闭自动样式注入并启用 `test.css: true`。
- `tsconfig.*`：移除 TypeScript 5.5 不支持项（`erasableSyntaxOnly`、`noUncheckedSideEffectImports`、`tsBuildInfoFile`）。

Build artifact highlights（见 `docs/logs/2025-10-12-frontend-build.log`）
- element-plus: 345.10 kB (gzip 112.12 kB)
- vue-vendor: 159.18 kB (gzip 59.10 kB)
- axios-lodash: 59.77 kB (gzip 22.47 kB)
- index: 26.12 kB (gzip 9.59 kB)

Result:
- 500 kB 相关体积警告已消除；构建成功且产物按模块拆分合理。
