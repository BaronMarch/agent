# 后端指南（Backend Guide）

后端基于 Django 5 与 Django REST Framework（DRF）。本指南包含项目结构、配置、运行、扩展点与排障建议。

## 依赖与版本（Dependencies）

参见 `backend/requirements.txt`：
- Django 5.2.6
- djangorestframework 3.16.x
- django-cors-headers 4.x
- psycopg2-binary（PostgreSQL 驱动）
- pillow（图片处理）

## 目录结构（Project Layout）

- `backend/manage.py`：管理脚本
- `backend/settings.py`：项目配置（Settings）
- `backend/urls.py`：URL 路由（Routing）
- `backend/asgi.py` / `backend/wsgi.py`：部署入口（ASGI/WSGI entrypoints）
- `backend/cms/`：内容管理模块（Content Management）
- `backend/core/`：通用能力（Common Utilities）
- `backend/templates/`：模板（如管理后台或邮件）
- `backend/media/`：媒体目录（开发环境）

## 配置（Configuration）

- 环境变量（Environment Variables）：见 [DEVELOPMENT.md](./DEVELOPMENT.md)
- CORS（跨域）：通过 `django-cors-headers` 控制（CORS_ALLOWED_ORIGINS）
- 数据库（Database）：
  - 开发：SQLite（`sqlite:///db.sqlite3`）
  - 生产：PostgreSQL（建议通过 `DATABASE_URL` 注入）
- 静态与媒体（Static & Media）：生产建议使用对象存储 + CDN

## API 规范（API Conventions）

- 风格：RESTful（DRF）
- 版本：`/api/v1/*`
- 鉴权（Authentication）：遵循当前实现方案（See [API.md](./API.md)）
- 分页/过滤/排序：建议统一使用 DRF 内置或扩展组件

## 运行与管理（Run & Admin）

- 迁移：`python backend/manage.py migrate`
- 超管：`python backend/manage.py createsuperuser`
- 开发启动：`python backend/manage.py runserver`
- 管理后台（Django Admin）：`/admin/`

## 日志与排障（Logging & Troubleshooting）

- 日志文件：`backend/backend.log`、`backend/server.log`（如项目中已配置）
- 常见问题：
  - 数据库连接失败：检查 `DATABASE_URL`、网络与权限
  - 跨域错误：确认 `CORS_ALLOWED_ORIGINS` 与前端地址
  - 静态与媒体：生产环境配置对象存储与签名 URL

## 扩展点（Extension Points）

- 模型（Models）/ 序列化（Serializers）/ 视图（Views）/ 路由（Routers）
- 管理后台（Admin）扩展：自定义列表、筛选器、动作

## 相关文档（Related Docs）
- [ARCHITECTURE.md](./ARCHITECTURE.md)
- [DATABASE.md](./DATABASE.md)
- [API.md](./API.md)
- [SECURITY.md](./SECURITY.md)
- [OPERATIONS.md](./OPERATIONS.md)
