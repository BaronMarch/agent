# Observability (Logs, Metrics, Traces)

为诊断与优化提供标准化可观测性方案。

## 日志（Logging）
- 级别：DEBUG/INFO/WARN/ERROR
- 字段：timestamp, level, service, request_id, user_id, ip, method, path, status, latency_ms
- 关键点：登录/登出、鉴权失败、导入/上传、删除、限速命中
- 敏感数据：禁止记录明文凭据、令牌、PII（除非脱敏）

## 指标（Metrics）
- 后端：请求计数、错误率、P95/P99 延迟、DB 查询耗时、缓存命中率
- 前端：FCP/LCP/TTI、错误计数、接口错误率
- 暴露：Prometheus 端点或日志上报

## 追踪（Tracing）
- request_id 贯穿前后端
- 关键链路采样：列表查询、详情、上传

## 告警（Alerting）
- 错误率、延迟、限速命中率异常阈值报警
- 存储容量/对象存储费用告警

## 验收
- 单问题可在 30 分钟内定位根因（通过日志+指标）
- 有基础阈值与通知路径（On-call 文档）
