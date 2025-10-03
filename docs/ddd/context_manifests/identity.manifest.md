# Identity Context Manifest

用于指导 Agent/脚本在处理 Identity（身份鉴权）上下文时的最小加载策略，确保上下文聚焦与低 token 消耗。

## 1. 操作步骤
1. 启动前阅读 `docs/ddd/overview.md`，明确 Identity 的职责与跨上下文协作点。
2. 按第 2 节顺序加载文档，避免一次性读取其他上下文资料。
3. 按第 3 节顺序索引/读取代码资源。
4. 执行 `docs/agents/CONTEXT_AGENT.md` 模板完成建模、实现、测试、文档更新。
5. 若涉及跨上下文契约或部署，切换 `INTEGRATION_AGENT.md` / `OPS_AGENT.md`。

## 2. 文档加载队列
1. `docs/GLOSSARY.md`
2. `docs/ddd/contexts.md`（定位 Identity 段落）
3. `docs/ddd/aggregates/identity.md`
4. `docs/modules/spec-backend-auth.md`
5. `docs/modules/spec-frontend-auth.md`
6. `docs/modules/security-module.md`
7. `docs/API.md`（聚焦 `/api/users/*` 端点、Session+CSRF 说明）
8. `docs/TESTING.md`
9. `docs/SECURITY.md`
10. `docs/SECURITY_CHECKLIST.md`
11. `docs/OPERATIONS.md`（若涉及账号运维、审计）
12. `docs/DEPLOYMENT.md`（若涉及安全策略部署、凭证管理）

## 3. 代码加载队列
1. `backend/core/views.py`（`UserViewSet` 与相关 API）
2. `backend/core/serializers.py`
3. `backend/core/models.py` 或 `backend/core/auth/` 相关模块
4. `backend/cms/views.py` 中调用身份接口的部分（用于理解依赖）
5. `backend/core/tests/test_auth*.py`、`backend/cms/tests/test_auth*.py`
6. `frontend-app/src/services/auth.ts`
7. `frontend-app/src/stores/auth.ts`
8. `frontend-app/src/services/api.ts`（CSRF 注入、拦截器）
9. `frontend-app/src/router/index.ts`（路由守卫）
10. `frontend-app/tests/unit/auth*.spec.ts`

如存在 `backend/core/identity/` 或 `frontend-app/src/modules/identity/` 等目录，请加载其全部文件。

## 4. 自动化脚本示例
```bash
#!/usr/bin/env bash
set -euo pipefail
ROOT="/Users/mini/projects/cli/lindencli"

DOCS=(
  docs/GLOSSARY.md
  docs/ddd/contexts.md
  docs/ddd/aggregates/identity.md
  docs/modules/spec-backend-auth.md
  docs/modules/spec-frontend-auth.md
  docs/modules/security-module.md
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
  backend/core/views.py
  backend/core/serializers.py
  backend/core/models.py
  backend/cms/views.py
  backend/core/tests
  backend/cms/tests
  frontend-app/src/services/auth.ts
  frontend-app/src/stores/auth.ts
  frontend-app/src/services/api.ts
  frontend-app/src/router/index.ts
  frontend-app/tests
)
for p in "${CODE[@]}"; do
  if [ -f "$ROOT/$p" ]; then cat "$ROOT/$p" >/dev/null; fi
  if [ -d "$ROOT/$p" ]; then find "$ROOT/$p" -type f -print0 | xargs -0 cat >/dev/null; fi
done
```

## 5. 运行记录要求
- 记录本 manifest 路径与当前 commit hash。
- 标注缺失文件或目录，并在 `docs/ddd/aggregates/identity.md` 的“重构行动项”登记补充计划。
- 将加载过的文件列表附在 PR 或交付报告供审核。
