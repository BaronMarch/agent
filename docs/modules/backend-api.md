# Backend API（后端接口层）

## 范围（Scope）
- DRF 视图（views）、路由（routers）、序列化（serializers）

## 版本与规范（Versioning & Conventions）
- `/api/v1/*`，统一错误码与响应格式

## 鉴权（Auth）
- 按现有实现方案（JWT/Session）

## 限流与审计（Rate Limit & Audit）
- 可在网关/中间件层实现
