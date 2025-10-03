# 安全基线（Security Baseline）

## 应用安全（AppSec）
- CSRF、XSS、SQL 注入防护（Sanitization & Validation）
- CORS：使用 `django-cors-headers` 精准放行前端域名
- 认证与授权（AuthN/Z）：按现有方案实现（JWT/Session + RBAC）

## 秘钥与配置（Secrets & Config）
- `.env` 管理，严禁提交密钥
- 生产环境使用密钥管理（Secret Manager）

## 传输与存储（Transport & Storage）
- 全站 HTTPS（TLS）
- 对象存储（S3 类）开启私有访问与签名 URL

## 依赖安全（Dependencies）
- 定期升级 `backend/requirements.txt` 与前端依赖
- 开启 Dependabot 或等效工具

## 相关文档（Related Docs）
- [API.md](./API.md)
- [OPERATIONS.md](./OPERATIONS.md)
