# 运维指南（Operations Guide）

## 监控与日志（Monitoring & Logging）
- 指标：响应时间、错误率、资源占用
- 日志：应用日志与 Nginx/容器日志

## 报警（Alerting）
- 基于阈值与异常检测的报警规则
- 值班（On-call）流程与升级策略（Escalation Policy）

## 变更（Change Management）
- 变更评审、窗口与回滚计划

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

## 事故流程（Incident Workflow）
1. 触发报警 → 建立工单/战情群 → 指派 IC（Incident Commander）
2. 初步分级（SEV1/2/3），拉取 Runbook；影响面与更新节奏
3. 缓解（Mitigation）与回滚（Rollback）；保留证据与时间线
4. 复盘（Postmortem）：72 小时内完成，输出改进项与负责人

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
- 日志巡检：错误 TopN、慢查询、OOM/重启
- 容量巡检：磁盘、对象存储用量、带宽/费用阈值
- 备份演练：每季度至少一次恢复演练（见 `PLAYBOOKS/backup-restore.md`）

## 交叉引用（Cross Links）
- `docs/OBSERVABILITY.md`、`docs/PERFORMANCE.md`、`docs/ERROR_HANDLING.md`
- `docs/DEPLOYMENT.md`、`docs/PLAYBOOKS/*`
