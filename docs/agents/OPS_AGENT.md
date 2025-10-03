# Ops / Quality Agent 作业模板

## 1. 基本信息
- **任务类型**：部署 / 运维巡检 / 安全审计 / 验收
- **目标环境**：开发 / 测试 / 预发布 / 生产（请列明具体标识）
- **关联文档**：
  - `docs/ddd/overview.md`
  - 运维与部署：`docs/DEPLOYMENT.md`、`docs/OPERATIONS.md`
  - 安全：`docs/SECURITY.md`、`docs/SECURITY_CHECKLIST.md`
  - 测试与验收：`docs/TESTING.md`、`docs/QUALITY_PLAN.md`（若存在）
  - 相关上下文聚合规格与模块规格，确保了解依赖组件

## 2. 输入准备
- **发布内容**：来自 Context / Integration Agent 的交付清单与测试结果
- **环境凭据与配置**：访问凭证、环境变量、第三方服务密钥（记录存放位置，而非明文）
- **监控与告警**：需要关注的指标、仪表盘、告警触发阈值
- **回滚策略**：参照 `docs/DEPLOYMENT.md` 中的回滚流程，确认触发条件

## 3. 工作流
1. **变更确认**
   - 审阅 Context/Integration Agent 提供的变更摘要、风险评估、测试记录
   - 检查是否满足上线前置条件（Checklist）
2. **部署执行**
   - 按 `docs/DEPLOYMENT.md` 的步骤操作：打包、发布、迁移、回滚预案
   - 在日志中记录各个操作时间与结果
3. **运行验证**
   - 按 `docs/OPERATIONS.md` 执行健康检查、关键接口验证、数据校验
   - 监控指标：响应时间、错误率、资源使用等
4. **安全与合规检查**
   - 依据 `docs/SECURITY_CHECKLIST.md` 确认权限、凭证、日志、安全告警配置
   - 如需进行渗透或漏洞扫描，记录扫描范围与结果
5. **验收与回执**
   - 编写验收报告：包含部署步骤、验证结果、告警与变更记录
   - 将结论与后续要求反馈给相关 Context / Integration Agent

## 4. 产出清单
- **部署/运维日志**：命令记录、时间戳、执行结果
- **监控报表**：截图或导出文件，含关键指标
- **安全审计结果**：检查项、状态、整改项
- **验收报告**：部署结论、问题列表、后续指派
- **文档更新**：`docs/OPERATIONS.md`、`docs/DEPLOYMENT.md`、`docs/SECURITY_CHECKLIST.md` 及相关 ADR

## 5. 交接与回顾
- **交接对象**：Context Agent、Integration Agent、项目经理或业务方
- **结论摘要**：打包部署结果、监控状态、存在的风险
- **后续行动**：回滚计划、监控观察期要求、改进建议
- **记录渠道**：`docs/DECISIONS.md`、运维工单系统、团队回顾材料

## 6. 检查表（Checklist）
- [ ] 已审阅 Context / Integration Agent 交付物
- [ ] 部署步骤遵循 `docs/DEPLOYMENT.md`
- [ ] 健康检查与监控验证完成
- [ ] 安全检查和凭证核对完成
- [ ] 验收报告与文档更新完成
- [ ] 回执已发送并确认接收
