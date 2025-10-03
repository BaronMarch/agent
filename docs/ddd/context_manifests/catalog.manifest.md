# Catalog Context Manifest

本清单用于指导 Agent 或自动化脚本在处理 Catalog 上下文时加载的全部资料与代码路径，确保上下文聚焦并降低 token 消耗。

## 1. 操作步骤
1. **初始化会话**：启动 Agent 后先阅读 `docs/ddd/overview.md`，确认 Catalog 任务范围。
2. **按顺序加载文档**：严格按照第 2 节列出的文档队列加载内容。读取完成后即可在内存中保留，避免重复请求。
3. **按顺序加载代码资源**：依据第 3 节列出的代码文件与目录进行加载或索引。处理结束后释放句柄。
4. **执行 `docs/agents/CONTEXT_AGENT.md` 流程**：完成领域设计、实现、测试、文档更新。
5. **记录交付**：更新 `docs/adr/`、`CHANGELOG.md`、`docs/ddd/aggregates/catalog.md` 中的变更内容，并将结果反馈给 Integration / Ops Agent（如适用）。

## 2. 文档加载队列
按下列顺序加载文档，建议自动化脚本逐条读取：
1. `docs/GLOSSARY.md`
2. `docs/ddd/contexts.md`（仅需保留 Catalog 段落）
3. `docs/ddd/aggregates/catalog.md`
4. `docs/modules/spec-backend-products.md`
5. `docs/modules/spec-frontend-products.md`
6. `docs/modules/spec-backend-import.md`
7. `docs/modules/spec-frontend-import.md`
8. `docs/API.md`（关注产品与分类相关 API）
9. `docs/TESTING.md`（契约与集成测试指引）
10. `docs/SECURITY.md`（与产品导入、权限控制相关章节）
11. `docs/SECURITY_CHECKLIST.md`
12. `docs/OPERATIONS.md`（如需运行后台批处理）
13. `docs/DEPLOYMENT.md`（涉及产品导入脚本部署时）

## 3. 代码加载队列
按下列顺序加载代码文件或目录：
1. `backend/cms/models.py`
2. `backend/cms/serializers.py`
3. `backend/cms/views.py`
4. `backend/cms/admin.py`
5. `backend/cms/tasks.py`（若存在批量导入 Celery 任务）
6. `backend/cms/tests/test_products.py`
7. `frontend-app/src/services/products.ts`
8. `frontend-app/src/services/categories.ts`
9. `frontend-app/src/views/Products.vue`
10. `frontend-app/src/views/ProductDetail.vue`
11. `frontend-app/src/components/ProductCard.vue`
12. `frontend-app/src/stores/catalog.ts`（若存在状态管理）
13. `frontend-app/tests/unit/products.spec.ts`

若目录中存在子模块（例如 `frontend-app/src/modules/catalog/`），请在加载时包含其全部文件，并记录在执行日志中。

## 4. 自动化脚本示例
以下示例展示如何在 shell 脚本中使用本清单加载资源：
```bash
#!/usr/bin/env bash
set -euo pipefail
ROOT="/Users/mini/projects/cli/lindencli"

# 逐条输出文档内容
declare -a DOCS=(
  "docs/GLOSSARY.md"
  "docs/ddd/contexts.md"
  "docs/ddd/aggregates/catalog.md"
  "docs/modules/spec-backend-products.md"
  "docs/modules/spec-frontend-products.md"
  "docs/modules/spec-backend-import.md"
  "docs/modules/spec-frontend-import.md"
  "docs/API.md"
  "docs/TESTING.md"
  "docs/SECURITY.md"
  "docs/SECURITY_CHECKLIST.md"
  "docs/OPERATIONS.md"
  "docs/DEPLOYMENT.md"
)

for doc in "${DOCS[@]}"; do
  cat "$ROOT/$doc" >/dev/null
done

# 按顺序索引代码文件
declare -a CODE=(
  "backend/cms/models.py"
  "backend/cms/serializers.py"
  "backend/cms/views.py"
  "backend/cms/admin.py"
  "backend/cms/tasks.py"
  "backend/cms/tests/test_products.py"
  "frontend-app/src/services/products.ts"
  "frontend-app/src/services/categories.ts"
  "frontend-app/src/views/Products.vue"
  "frontend-app/src/views/ProductDetail.vue"
  "frontend-app/src/components/ProductCard.vue"
  "frontend-app/src/stores/catalog.ts"
  "frontend-app/tests/unit/products.spec.ts"
)

for file in "${CODE[@]}"; do
  if [ -f "$ROOT/$file" ]; then
    cat "$ROOT/$file" >/dev/null
  fi
  if [ -d "$ROOT/$file" ]; then
    find "$ROOT/$file" -type f -print0 | xargs -0 cat >/dev/null
  fi
done
```

## 5. 运行记录要求
- 在会话日志中记录本 manifest 的版本（文件路径与 commit hash）。
- 标记任何缺失的文件或目录，并在 `docs/ddd/aggregates/catalog.md` 的“重构行动项”部分登记补充计划。
- 完成任务后，将加载过的文件列表附在交付报告或 PR 描述中，供审核人员复核。
