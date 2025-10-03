# 开发指南（Development Guide）

本指南描述本地开发环境搭建、运行与调试方式，以及团队协作规范。

## 环境（Environment）

- Python 3.11+ / pip
- Node.js 18+ / npm
- 数据库：本地默认 SQLite；生产 PostgreSQL（详见 DATABASE.md）
- 环境变量：`backend/.env` 与 `frontend-app/.env`（示例字段见下）

### 后端 .env（示例）
```
DJANGO_DEBUG=True
DJANGO_SECRET_KEY=your_local_dev_key
DATABASE_URL=sqlite:///db.sqlite3
ALLOWED_HOSTS=localhost,127.0.0.1
CORS_ALLOWED_ORIGINS=http://localhost:5173
```

### 前端 .env（示例）
```
VITE_API_BASE=http://127.0.0.1:8000/api/v1
```

## 启动（Run）

- 后端
  - 安装依赖：`pip install -r backend/requirements.txt`
  - 迁移数据库：`python backend/manage.py migrate`
  - 运行开发服务：`python backend/manage.py runserver`

- 前端
  - 安装依赖：`npm install`（于 `frontend-app/` 下）
  - 运行：`npm run dev`
  - 构建：`npm run build`

## 调试（Debugging）

- 日志位置：`backend/backend.log`、`backend/server.log`（如启用）
- 推荐在前端对 API 请求添加拦截器（Axios Interceptor），统一处理错误提示

## 协作规范（Collaboration）

- 分支（Branches）：`main`（稳定）/`develop`（集成）/`feature/*`/`hotfix/*`
- 提交（Commits）：建议遵循 Conventional Commits（feat/fix/docs/refactor/test/chore）
- PR 评审清单：可读性、边界条件、错误处理、日志与监控、测试覆盖率

## 相关文档（Related Docs）
- [STYLEGUIDE.md](./STYLEGUIDE.md)
- [BACKEND.md](./BACKEND.md)
- [FRONTEND.md](./FRONTEND.md)
- [API.md](./API.md)
