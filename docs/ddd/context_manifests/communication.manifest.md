# Communication Context Manifest

用于指导 Agent/脚本在处理 Communication（客户交流）上下文时的最小加载清单，减少无关文件读取并保持上下文隔离。

## 1. 操作步骤
1. 启动前先阅读：`docs/ddd/overview.md`，确认本次任务范围与 Agent 类型。
2. 按本文档第 2 节“文档加载队列”顺序读取资料。
3. 按第 3 节“代码加载队列”顺序索引或读取代码文件/目录。
4. 遵循 `docs/agents/CONTEXT_AGENT.md` 工作流完成实现/重构/测试/文档更新。
5. 若涉及跨上下文或部署，切换到 `INTEGRATION_AGENT.md` / `OPS_AGENT.md`。

## 2. 文档加载队列（严格顺序）
1. `docs/GLOSSARY.md`
2. `docs/ddd/contexts.md`（仅保留 Communication 段落）
3. `docs/ddd/aggregates/communication.md`
4. `docs/modules/spec-backend-messages.md`
5. `docs/modules/spec-frontend-user-messages.md`
6. `docs/API.md`（聚焦 messages 相关端点与约定）
7. `docs/TESTING.md`（契约测试与集成测试指引）
8. `docs/SECURITY.md`（权限/限速/日志策略）
9. `docs/SECURITY_CHECKLIST.md`
10. `docs/OPERATIONS.md`（导出/审计/归档流程，如适用）
11. `docs/DEPLOYMENT.md`（如涉及导出任务或通知通道的部署）

## 3. 代码加载队列（按序）
1. `backend/cms/views.py`（`MessageViewSet`、`UserMessageViewSet`）
2. `backend/cms/serializers.py`
3. `backend/cms/models.py`（若有 `Message` 相关模型）
4. `backend/cms/tests/` 下与消息相关测试
5. `frontend-app/src/services/messages.ts`
6. `frontend-app/src/services/user-messages.ts`
7. `frontend-app/src/views/user/UserMessages.vue`
8. `frontend-app/src/stores/`（若存在 message/inbox 相关 store）
9. `frontend-app/tests/` 下与消息相关测试

如存在 `backend/cms/communication/` 或 `frontend-app/src/modules/communication/` 子目录，请在加载时包含其全部文件。

## 4. 自动化脚本示例
```bash
#!/usr/bin/env bash
set -euo pipefail
ROOT="/Users/mini/projects/cli/lindencli"

DOCS=(
  docs/GLOSSARY.md
  docs/ddd/contexts.md
  docs/ddd/aggregates/communication.md
  docs/modules/spec-backend-messages.md
  docs/modules/spec-frontend-user-messages.md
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
  frontend-app/src/services/messages.ts
  frontend-app/src/services/user-messages.ts
  frontend-app/src/views/user/UserMessages.vue
  frontend-app/src/stores
  frontend-app/tests
)
for p in "${CODE[@]}"; do
  if [ -f "$ROOT/$p" ]; then cat "$ROOT/$p" >/dev/null; fi
  if [ -d "$ROOT/$p" ]; then find "$ROOT/$p" -type f -print0 | xargs -0 cat >/dev/null; fi
done
```

## 5. 运行记录要求
- 记录本 manifest 的路径与当前 commit hash。
- 标注缺失文件/目录并在 `docs/ddd/aggregates/communication.md` 的“重构行动项”中登记。
- 将本次加载过的文件列表附在 PR 描述或交付报告，便于复核。
