# Security Checklist

上线前逐项确认，降低安全风险。

## 鉴权与权限
- [ ] 采用 Session+CSRF；写操作校验 CSRF
- [ ] 受保护端点统一 `IsAuthenticated`
- [ ] 前端 401 拦截与回首页逻辑验证

## 输入与校验
- [ ] 前后端校验一致（长度、格式、必填）
- [ ] 文件上传类型与大小限制生效（图片/视频/文档；≤10MB）

## 数据与日志
- [ ] 日志不含敏感数据（脱敏处理）
- [ ] 重要操作有审计（导入、删除、权限变更）

## CORS/CSRF
- [ ] 精确配置 `CORS_ALLOWED_ORIGINS`、`CSRF_TRUSTED_ORIGINS`
- [ ] 浏览器端请求具备 `X-CSRFToken`

## 依赖与构建
- [ ] 依赖扫描（pip/npm audit）
- [ ] 生产构建不含调试开关；`DJANGO_DEBUG=false`

## 备份与恢复
- [ ] 数据库/对象存储定期备份，演练恢复
- [ ] 有事故响应与回滚预案（见 `PLAYBOOKS/*`）
