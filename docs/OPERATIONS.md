# 运维指南（Operations Guide）

## 监控与日志（Monitoring & Logging）
- 指标：响应时间、错误率、资源占用
- 日志：应用日志与 Nginx/容器日志

## 报警（Alerting）
- 基于阈值与异常检测的报警规则
- 值班（On-call）流程与升级策略（Escalation Policy）

## 变更（Change Management）
- 变更评审、窗口与回滚计划
- 提交前需确认对应 PR 通过 **Backend CI**（`.github/workflows/backend-ci.yml`）与前端/集成流水线
- 代码合入 `develop` 后，通过 `make daily-end` 在 `DDD.md` 记录变更摘要，便于审计

## 故障排查（Troubleshooting）
- 参见 `PLAYBOOKS/incident-response.md`

## 相关文档（Related Docs）
- [PLAYBOOKS/oncall.md](./PLAYBOOKS/oncall.md)
- [PLAYBOOKS/incident-response.md](./PLAYBOOKS/incident-response.md)

---

## 服务目标（SLO/SLA/SLI）
- SLI：请求成功率、P95/P99 延迟、媒体上传成功率
- SLO：月度 P95 < 200ms、错误率 < 1%（可按服务细化）
- 错误预算：基于 SLO 计算，超额时冻结非紧急变更

## 值班与升级（On-call & Escalation）
- 值班表：周轮转，一级响应 15 分钟内确认，30 分钟内缓解
- 升级路径：一级 → 二级 → 负责人 → 业务方；见 `PLAYBOOKS/oncall.md`

## 发布与部署（Deployment Pipeline）
- **阶段**：准备 → 构建 → 部署 → 验证 → 记录
- **工具**：GitHub Actions `backend-ci.yml` 校验依赖、迁移、测试；可扩展前端/集成流水线
- **准备检查**：
  - **环境变量**：确认 `backend/.env`、GitHub Secrets 已更新（`DATABASE_URL`、`DJANGO_SECRET_KEY`、CORS/CSRF 域）
  - **数据库备份**：执行 `make db-backup`（或参见 `docs/PLAYBOOKS/backup-restore.md`）并存档
  - **文档同步**：确保 `docs/ENVIRONMENT.md` 与 `backend/requirements.txt` 已通过 `generate_env_doc.py` 对齐
- **部署脚本**：
  - 后端：`python manage.py migrate --noinput` → `python manage.py collectstatic --noinput`
  - 前端：`npm install --prefix frontend-app` → `npm run build --prefix frontend-app`
- **验证**：运行 `python manage.py check`、`python manage.py test cms.tests.test_cart_communication`，前端执行 `npm run test --prefix frontend-app`
- **记录**：在 `DDD.md` 追加部署记录，并在 `docs/PLAYBOOKS/release.md` 标注执行人/窗口

## 回滚协同（Rollback Coordination）
- 回滚触发条件详见 `docs/PLAYBOOKS/rollback.md`
- 需确保：
  - **数据库**：若部署包含迁移，先执行 `pg_restore` 或 `python manage.py migrate <prev_migration>` 回退
  - **应用包**：恢复上一版本容器镜像/构建产物
  - **静态资源**：若使用 CDN，刷新缓存或切换回旧版本
- 回滚后运行健康检查脚本与关键测试（后台 `python manage.py test`，前端 `npm run test`）
- 在 `DDD.md` 记录时间线和责任人，48 小时内更新 `docs/PLAYBOOKS/rollback.md` 复盘条目

## 事故流程（Incident Workflow）
1. 触发报警 → 建立工单/战情群 → 指派 IC（Incident Commander）
2. 初步分级（SEV1/2/3），拉取 Runbook；影响面与更新节奏
3. 缓解（Mitigation）与回滚（Rollback）；保留证据与时间线
4. 复盘（Postmortem）：72 小时内完成，输出改进项与负责人，关键结论同步 `DDD.md`、`docs/PLAYBOOKS/incident-response.md`

## 运行手册（Runbooks）
- 媒体上传失败率高：检查对象存储/配额/带宽，降级占位与队列重试
- 数据库连接池耗尽：增加连接池/排查慢查询/限流
- 错误率飙升：回滚最近发布、开启降级开关（只读模式/禁用非核心）

## 变更治理（Change Governance）
- 发布窗口：工作日 10:00–17:00；高风险变更需业务方确认
- Gate：
  - 必须通过 CI（前端/后端/集成）
  - `SECURITY_CHECKLIST.md` 关键项完成
  - 有回滚方案与数据备份（如涉及迁移）

## 日常运维（Daily Ops）
- 日志巡检：错误 TopN、慢查询、OOM/重启；必要时回放 `backend/server.log`
- 容量巡检：磁盘、对象存储用量、带宽/费用阈值；超过 70% 触发扩容计划
- 备份演练：每季度至少一次恢复演练（见 `PLAYBOOKS/backup-restore.md`），结果记录在 `DDD.md` 并更新 `docs/PLAYBOOKS/backup-restore.md`
- 任务例行：使用 `make daily-start` / `make daily-end` 保持双轨文档同步

## 交叉引用（Cross Links）
- `docs/OBSERVABILITY.md`、`docs/PERFORMANCE.md`、`docs/ERROR_HANDLING.md`
- `docs/DEPLOYMENT.md`、`docs/PLAYBOOKS/*`
