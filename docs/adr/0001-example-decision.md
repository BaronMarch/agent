# ADR-0001: Adopt Session + CSRF for Authentication

- Status: Accepted
- Date: 2025-09-24

## Context
前后端分离，需选择可行且安全的鉴权方案；结合现状（`api.ts` 已启用 `withCredentials` 与 CSRF 注入），团队也熟悉 Django Session。

## Decision
- 采用 Session + CSRF；前端携带 Cookie，写操作注入 `X-CSRFToken`
- 端点：`/api/users/login|logout|me/` 用于登录/登出/态校验

## Consequences
- 正面：与 DRF 原生生态适配；同域安全；实现简单
- 负面：跨域部署需配 CORS；移动端需额外适配

## Alternatives Considered
- JWT（更适合多端与无状态 API；但引入刷新、存储与吊销复杂度）

## References
- `docs/API.md`、`docs/modules/security-module.md`
