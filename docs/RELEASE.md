# Release Guide

本指南规范化发布流程，确保可重复、可审计、可回滚。

## 版本与分支（Versioning & Branches）
- 语义化版本（SemVer）：`MAJOR.MINOR.PATCH`
- 发布分支：从 `develop` 合并到 `main`，打 tag：`vX.Y.Z`
- 必须更新：`CHANGELOG.md`、`ROADMAP.md`（如有）

## 发布前检查（Pre-flight Checklist）
- 构建通过：前端 `frontend-ci.yml`、后端 `backend-ci.yml`、集成 `integration-ci.yml`
- 数据库：`python manage.py makemigrations --check --dry-run`
- 安全：`SECURITY_CHECKLIST.md` 逐项确认
- 性能与容量：`PERFORMANCE.md` 的关键指标核对

## 发布步骤（Steps）
1. 创建 Release PR，目标 `main`，附：
   - 变更说明（`CHANGELOG.md`）
   - 风险与回滚方案（引用 `PLAYBOOKS/rollback.md`）
   - 验收清单（关键用户流与页面）
2. 合并后打 tag：`vX.Y.Z`
3. 触发部署（参考 `DEPLOYMENT.md`，可由 CI 自动化实现）
4. 发布验证：
   - 前端关键路径与语言切换
   - 后端健康检查与核心 API
   - 媒体上传与权限
5. 监控与观测：观察 30–60 分钟核心指标与日志（参考 `OBSERVABILITY.md`）

## 回滚（Rollback）
- 标准回滚流程：参考 `PLAYBOOKS/rollback.md`
- 数据变更回滚：如涉及不可逆迁移，需准备补救脚本与数据备份（参考 `PLAYBOOKS/backup-restore.md`）
