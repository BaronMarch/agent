# Content Context Manifest

用于指导 Agent/脚本在处理 Content（企业内容）上下文时的最小加载清单，确保上下文聚焦与低 token 消耗。

## 1. 操作步骤
1. 启动前阅读 `docs/ddd/overview.md`，确认 Content 相关流程与 Agent 职责。
2. 按第 2 节顺序加载文档，无需一次性读取全仓库。
3. 按第 3 节顺序索引/读取代码资源。
4. 执行 `docs/agents/CONTEXT_AGENT.md` 模板完成建模、实现、测试与文档更新。
5. 如遇跨上下文或部署事项，切换至 `INTEGRATION_AGENT.md` 或 `OPS_AGENT.md`。

## 2. 文档加载队列
1. `docs/GLOSSARY.md`
2. `docs/ddd/contexts.md`（定位 Content 段落）
3. `docs/ddd/aggregates/content.md`
4. `docs/modules/spec-backend-pages.md`
5. `docs/modules/spec-backend-about.md`
6. `docs/modules/spec-backend-contact-info.md`
7. `docs/modules/spec-frontend-about.md`
8. `docs/modules/spec-frontend-contact.md`
9. `docs/API.md`（聚焦 pages/about/contact-info 相关端点）
10. `docs/TESTING.md`
11. `docs/SECURITY.md`
12. `docs/SECURITY_CHECKLIST.md`
13. `docs/OPERATIONS.md`（若涉及缓存刷新、发布流程）
14. `docs/DEPLOYMENT.md`（若需要部署内容同步任务）

## 3. 代码加载队列
1. `backend/cms/views.py`（`PageViewSet`、`AboutViewSet`、`ContactInfoViewSet`）
2. `backend/cms/serializers.py`
3. `backend/cms/models.py`
4. `backend/cms/tests/test_pages*.py`
5. `backend/cms/tests/test_contact*.py`
6. `frontend-app/src/views/About.vue`
7. `frontend-app/src/views/Contact.vue`
8. `frontend-app/src/services/api.ts`
9. `frontend-app/src/stores/app.ts`
10. `frontend-app/tests/unit/content*.spec.ts`

如存在 `backend/cms/content/` 或 `frontend-app/src/modules/content/` 等目录，请加载其全部文件。

## 4. 自动化脚本示例
```bash
#!/usr/bin/env bash
set -euo pipefail
ROOT="/Users/mini/projects/cli/lindencli"

DOCS=(
  docs/GLOSSARY.md
  docs/ddd/contexts.md
  docs/ddd/aggregates/content.md
  docs/modules/spec-backend-pages.md
  docs/modules/spec-backend-about.md
  docs/modules/spec-backend-contact-info.md
  docs/modules/spec-frontend-about.md
  docs/modules/spec-frontend-contact.md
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
  frontend-app/src/views/About.vue
  frontend-app/src/views/Contact.vue
  frontend-app/src/services/api.ts
  frontend-app/src/stores/app.ts
  frontend-app/tests
)
for p in "${CODE[@]}"; do
  if [ -f "$ROOT/$p" ]; then cat "$ROOT/$p" >/dev/null; fi
  if [ -d "$ROOT/$p" ]; then find "$ROOT/$p" -type f -print0 | xargs -0 cat >/dev/null; fi
done
```

## 5. 运行记录要求
- 记录本 manifest 路径与当前 commit hash。
- 标注缺失文件或目录，并在 `docs/ddd/aggregates/content.md` 的“重构行动项”登记补充计划。
- 将实际加载文件列表附在 PR 描述或交付报告中供审核。
