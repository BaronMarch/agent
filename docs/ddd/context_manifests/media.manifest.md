# Media Context Manifest

用于指导 Agent/脚本在处理 Media（多媒体资产）上下文时的最小加载策略，确保上下文聚焦与低 token 消耗。

## 1. 操作步骤
1. 启动前阅读 `docs/ddd/overview.md`，确认 Media 相关任务范围与 Agent 协作流程。
2. 按第 2 节顺序加载文档，避免一次性读取全部内容。
3. 按第 3 节顺序索引/读取代码资源。
4. 执行 `docs/agents/CONTEXT_AGENT.md` 工作流完成实现/重构/测试/文档更新。
5. 如涉及跨上下文协作或部署，切换 `INTEGRATION_AGENT.md` / `OPS_AGENT.md`。

## 2. 文档加载队列
1. `docs/GLOSSARY.md`
2. `docs/ddd/contexts.md`（定位 Media 段落）
3. `docs/ddd/aggregates/media.md`
4. `docs/modules/spec-backend-media.md`
5. `docs/modules/spec-frontend-media.md`
6. `docs/API.md`（聚焦媒体上传、重复检查、统计端点）
7. `docs/TESTING.md`
8. `docs/SECURITY.md`
9. `docs/SECURITY_CHECKLIST.md`
10. `docs/OPERATIONS.md`（如涉及存储清理、审计）
11. `docs/DEPLOYMENT.md`（如涉及对象存储、CDN 配置）

## 3. 代码加载队列
1. `backend/cms/views.py`（`MediaViewSet`）
2. `backend/cms/serializers.py`
3. `backend/cms/models.py`
4. `backend/cms/tests/test_media*.py`
5. `backend/cms/tasks.py`（若有异步处理/清理任务）
6. `frontend-app/src/services/media.ts`
7. `frontend-app/src/views/` 中媒体库相关组件/页面
8. `frontend-app/src/components/` 中上传/预览组件
9. `frontend-app/tests/` （与媒体相关的单元/E2E 测试）

若存在 `backend/cms/media/` 或 `frontend-app/src/modules/media/` 等子目录，请加载其全部文件。

## 4. 自动化脚本示例
```bash
#!/usr/bin/env bash
set -euo pipefail
ROOT="/Users/mini/projects/cli/lindencli"

DOCS=(
  docs/GLOSSARY.md
  docs/ddd/contexts.md
  docs/ddd/aggregates/media.md
  docs/modules/spec-backend-media.md
  docs/modules/spec-frontend-media.md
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
  frontend-app/src/services/media.ts
  frontend-app/src/views
  frontend-app/src/components
  frontend-app/tests
)
for p in "${CODE[@]}"; do
  if [ -f "$ROOT/$p" ]; then cat "$ROOT/$p" >/dev/null; fi
  if [ -d "$ROOT/$p" ]; then find "$ROOT/$p" -type f -print0 | xargs -0 cat >/dev/null; fi
done
```

## 5. 运行记录要求
- 记录本 manifest 路径与当前 commit hash。
- 标注缺失文件或目录，并在 `docs/ddd/aggregates/media.md` 的“重构行动项”登记补充计划。
- 将已加载文件列表附在 PR/交付报告供审核。
