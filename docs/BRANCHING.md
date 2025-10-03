# Branching Strategy

## 分支模型（Git Branch Model）
- main：稳定分支，可随时发布
- develop：日常集成分支
- feature/*：功能开发分支，合入 develop
- fix/*：缺陷修复分支，合入 develop（紧急修复可 hotfix 到 main）
- hotfix/*：线上紧急修复，合入 main 与 develop

## 提交流程（Flow）
- 从 `develop` 切出 `feature/*`
- 完成开发与自检 → 提 PR 合入 `develop`
- 发布前从 `develop` 合入 `main`，打 tag，更新 `CHANGELOG.md`

## 命名规范（Naming）
- feature/short-desc
- fix/bug-123-short-desc
- hotfix/urgent-issue

## 保护与检查（Protection）
- 保护 `main` 与 `develop` 分支：要求 PR、至少 1 审查、CI 通过
- 合并策略：Squash & Merge（保持历史整洁）
