# Cart Context Manifest

用于指导 Agent/脚本在处理 Cart（采购清单）上下文时的最小加载策略，保证上下文聚焦并降低 token 消耗。

## 1. 操作步骤
1. 启动前阅读 `docs/ddd/overview.md`，明确 Cart 相关流程与 Agent 分工。
2. 按本 manifest 第 2 节顺序加载文档。
3. 按第 3 节顺序读取/索引代码资源。
4. 执行 `docs/agents/CONTEXT_AGENT.md` 工作流完成建模、实现、测试、文档更新。
5. 若出现跨上下文或部署需求，切换 `INTEGRATION_AGENT.md` / `OPS_AGENT.md`。

## 2. 文档加载队列
1. `docs/GLOSSARY.md`
2. `docs/ddd/contexts.md`（仅保留 Cart 段落）
3. `docs/ddd/aggregates/cart.md`
4. `docs/modules/spec-backend-cart.md`
5. `docs/modules/spec-frontend-cart.md`
6. `docs/modules/spec-frontend-products.md`
7. `docs/API.md`（聚焦购物车、同步、合并端点）
8. `docs/TESTING.md`
9. `docs/SECURITY.md`
10. `docs/SECURITY_CHECKLIST.md`
11. `docs/OPERATIONS.md`（若涉及导出或批处理）
12. `docs/DEPLOYMENT.md`（若需部署同步/导出任务）

## 3. 代码加载队列
1. `backend/cms/views.py`（`CartViewSet`）
2. `backend/cms/serializers.py`
3. `backend/cms/models.py`
4. `backend/cms/tests.py`（购物车测试用例）
5. `backend/cms/tasks.py`（若有批处理/导出）
6. `frontend-app/src/stores/cart.ts`
7. `frontend-app/src/views/Contact.vue`
8. `frontend-app/src/components/ProductCard.vue`
9. `frontend-app/src/services/products.ts`
10. `frontend-app/src/services/api.ts`（复用的 Axios 客户端与 CSRF 注入）
11. `frontend-app/tests/`（若存在；当前仓库尚无 Cart 相关测试，可在补充测试后添加）

如存在 `backend/cms/cart/` 或 `frontend-app/src/modules/cart/` 子目录，请加载目录内全部文件。

## 4. 自动化脚本示例
```bash
#!/usr/bin/env bash
set -euo pipefail
ROOT="/Users/mini/projects/cli/lindencli"

DOCS=(
  docs/GLOSSARY.md
  docs/ddd/contexts.md
  docs/ddd/aggregates/cart.md
  docs/modules/spec-backend-cart.md
  docs/modules/spec-frontend-cart.md
  docs/modules/spec-frontend-products.md
  docs/API.md
  docs/TESTING.md
  docs/SECURITY.md
  docs/SECURITY_CHECKLIST.md
  docs/OPERATIONS.md
  docs/DEPLOYMENT.md
)
for d in "${DOCS[@]}"; do
  [ -f "$ROOT/$d" ] && cat "$ROOT/$d" >/dev/null || true
done

CODE=(
  backend/cms/views.py
  backend/cms/serializers.py
  backend/cms/models.py
  backend/cms/tests
  backend/cms/tasks.py
  frontend-app/src/stores/cart.ts
  frontend-app/src/views/Contact.vue
  frontend-app/src/components/ProductCard.vue
  frontend-app/src/services/products.ts
  frontend-app/src/services/cart.ts
  frontend-app/tests
)
for p in "${CODE[@]}"; do
  if [ -f "$ROOT/$p" ]; then cat "$ROOT/$p" >/dev/null; fi
  if [ -d "$ROOT/$p" ]; then find "$ROOT/$p" -type f -print0 | xargs -0 cat >/dev/null; fi
done
```

## 5. 运行记录要求
- 记录本 manifest 路径与 commit hash。
- 标注缺失文件/目录，并在 `docs/ddd/aggregates/cart.md` 的“重构行动项”登记补充计划。
- 将已加载文件列表附在 PR 或交付报告，便于审核。
