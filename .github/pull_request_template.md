# Pull Request Template

## Summary
- 变更的目的与范围
- 影响的模块（`backend/...`、`frontend-app/...`、`docs/...`）

## Related
- Issues: closes #...
- 参考链接：ADR/设计/文档 `docs/...`

## Type of change
- [ ] feat
- [ ] fix
- [ ] docs
- [ ] refactor
- [ ] perf
- [ ] test
- [ ] ci
- [ ] chore

## Changes
- 关键改动列表（代码/配置/文档）

## How to Test
- 环境/依赖准备
```bash
# Backend 示例
pip install -r backend/requirements.txt
python backend/manage.py test

# Frontend 示例
pnpm -C frontend-app install
pnpm -C frontend-app test
pnpm -C frontend-app run e2e
```
- 操作步骤与预期结果

## Screenshots/Recordings
- UI 变更附带截图或录屏

## CI status and links
- Backend CI: <link>
- Frontend CI: <link>
- Integration CI: <link>

## E2E status and links
- E2E: <status/summary>
- Report (artifact or path): `frontend-app/playwright-report/index.html` or Actions Artifact link

## Risk and mitigation
- 兼容性/回滚/迁移影响与手顺

## Checklist
- [ ] 本地自测通过（单元/集成/E2E）
- [ ] 已更新文档（`docs/...`、`DDDMANUAL.md`、必要时 `DDD.md` 引用）
- [ ] E2E 证据已提供（报告路径或 Actions Artifact 链接）
- [ ] 已在 `DDD.md` 文末追加本次会话/变更的原文与引用（保持仅追加）
- [ ] 安全与性能影响评估
- [ ] 无破坏性变更，或已提供迁移与回滚方案
- [ ] 变更粒度合理、commit 信息清晰
- [ ] 关联 Issue/PR/ADR 链接完整
- [ ] CI 全部通过（Backend/Frontend/Integration）
