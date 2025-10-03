# Contributing Guide

本指南帮助你高效、安全地为项目贡献代码与文档。
## 提交流程（Workflow）
- 基于 `BRANCHING.md` 的分支策略创建分支：`feature/*`、`fix/*`、`docs/*`
- 本地自检：
  - 前端：`npm run build`（`frontend-app/`）
  - 后端：`python manage.py check`、`makemigrations --check`、`test`（`backend/`）
- 依赖更新：若调整 `backend/requirements.txt`，请执行 `make sync-env-doc`（或 `make check-env-doc` 验证）以同步 `docs/ENVIRONMENT.md`。
- 提 PR：使用 `docs/.github/PULL_REQUEST_TEMPLATE.md`，关联 Issue，给出截图或录屏（如 UI 改动）
- 评审：参考 `CODE_REVIEW_CHECKLIST.md`，至少 1 名 Reviewer 通过
- 合并：遵循 `RELEASE.md` 的发布规则与 `CHANGELOG.md` 的变更记录

- 上传校验与后端白名单保持一致（参见 `spec-frontend-media.md`）

## 文档与测试（Docs & Tests）
- 新功能必须更新相应模块文档（`docs/modules/*`）与 `API.md`
- 关键逻辑增加测试（后端 `manage.py test`；前端建议 Vitest/Cypress）
- 运行结果、截图与样例数据一并附上

## 变更记录（Changelog）
- 更新 `CHANGELOG.md`，遵循 SemVer；如为破坏性变更，需醒目标注与迁移指南
