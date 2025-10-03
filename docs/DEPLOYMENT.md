# 部署指南（Deployment Guide）

- 环境矩阵（Environments）：Dev / Staging / Prod
- 容器化（Docker）：建议将前后端与 Nginx 反向代理容器化
- CI/CD：GitHub Actions（构建、测试、部署）

## 示例流程（Example Flow）
1. Push 触发 CI
2. 安装依赖并运行测试
3. 构建镜像并推送镜像仓库
4. 部署至目标环境（SSH/Runner/K8s 等）

## 配置（Config）
- 环境变量注入（.env / Secrets）
- 数据库连接与迁移执行（migrate）

## 回滚（Rollback）
- 参见 [PLAYBOOKS/rollback.md](./PLAYBOOKS/rollback.md)

## 相关文档（Related Docs）
- [OPERATIONS.md](./OPERATIONS.md)
- [PLAYBOOKS/release.md](./PLAYBOOKS/release.md)

---

## 环境与拓扑（Environments & Topology）
- Dev：本地 `runserver` + Vite dev；SQLite，媒体走本地 `media/`
- Staging：Docker Compose 或 K8s；Postgres + 对象存储（建议），开启观测
- Prod：K8s/Compose + 反向代理（Nginx/Caddy）；强制 HTTPS 与 HSTS

## 部署步骤（详版）
1. 构建镜像
   - backend: `docker build -t app-backend:$(git rev-parse --short HEAD) backend/`
   - frontend: `npm run build` → `dist/` → 交付到 CDN 或容器静态目录
2. 数据库迁移（先跑）
   - `python manage.py migrate --noinput`
3. 静态资源收集（如启用）：
   - `python manage.py collectstatic --noinput`
4. 滚动发布（无中断）
   - K8s：`Deployment` 滚动更新，`maxUnavailable=0`
   - Compose：蓝绿或双实例切换负载
5. 健康检查
   - 后端 `/healthz`（建议补充）；前端关键路径与 API 核查

## 媒体与静态（Static & Media）
- 静态（前端构建产物）建议走 CDN，长缓存 + 文件名哈希
- 媒体（用户/后台上传）建议对象存储（S3/OSS）+ CDN；删除/权限按 SDK 管理

## 秘密与配置（Secrets & Config）
- Secrets：使用平台密钥服务注入（K8s Secret、GitHub Environments）
- Config：`DATABASE_URL`、CORS/CSRF、对象存储密钥、日志/上报开关

## 监控与回滚（Monitoring & Rollback）
- 监控：发布后观察 30–60 分钟（见 `OBSERVABILITY.md`）
- 回滚：按 `PLAYBOOKS/rollback.md`；数据库迁移需评估可逆性（必要时准备回滚脚本）
