# Environment & Configuration

统一管理开发/测试/预生产/生产环境的变量、密钥与连接信息。

## 环境矩阵（Environments）
- dev（本地开发）：最少依赖，SQLite/本地媒体
- test（CI/自动化测试）：Postgres（容器）、最小外部依赖
- staging（预生产）：与生产同构，较小配额
- prod（生产）：高可用、可观测、备份与审计

## 配置来源（Configuration Sources）
- Django：`.env`（本地）与环境变量（容器/云），通过 `django-environ`/`os.environ`
- Vue 前端：`.env.development`/`.env.production` 注入 `import.meta.env`

## 后端依赖（Dependencies）
- 如新增/更新依赖，请运行 `python3 scripts/generate_env_doc.py --requirements backend/requirements.txt --doc docs/ENVIRONMENT.md` 自动同步清单。
- 下方列表由脚本生成，请勿手工编辑：
  - 请修改 `backend/requirements.txt` 后再运行脚本，或执行 `make sync-env-doc`（若已创建别名）。

<!-- BEGIN_BACKEND_DEPENDENCIES -->
- 核心框架：`asgiref==3.9.1`、`Django==4.2.25`、`djangorestframework==3.16.1`
- 数据处理：`pandas==2.2.2`（`cms.views` 导出功能需要）
- 数据库与配置：`psycopg2-binary==2.9.9`、`python-decouple==3.8`、`sqlparse==0.5.3`
- 其他：`django-cors-headers==4.7.0`、`Pillow==11.3.0`、`uv==0.7.20`、`PyYAML==6.0.2`
<!-- END_BACKEND_DEPENDENCIES -->

## 关键变量（Backend）
- `DATABASE_URL`：`postgres://user:pass@host:5432/db`（dev 可用 sqlite3）
- `DJANGO_SECRET_KEY`：强随机；禁止提交到 Git
- `DJANGO_DEBUG`：dev=true，生产必须 false
- CORS/CSRF：`CORS_ALLOWED_ORIGINS`、`CSRF_TRUSTED_ORIGINS`
- 媒体：`MEDIA_ROOT`、`MEDIA_URL`；生产建议对象存储及签名 URL

## 关键变量（Frontend）
- `VITE_API_URL`：后端 API 根地址
- `VITE_SENTRY_DSN`（可选）：前端错误上报

## 秘密管理（Secrets Management）
- dev：`.env` 存本地，不入库
- CI：GitHub Environments/Secrets
- 生产：云密钥管理服务（KMS/Secrets Manager）

## 配置校验（Validation）
- 后端启动时对关键变量做存在性与格式校验，失败即退出
- CI 在 `backend-ci.yml` 增加最小检查任务（可拓展）

## 示例（Backend .env）
```
DJANGO_DEBUG=true
DJANGO_SECRET_KEY=change-me
DATABASE_URL=sqlite:///db.sqlite3
CORS_ALLOWED_ORIGINS=http://localhost:5173
CSRF_TRUSTED_ORIGINS=http://localhost:5173
```
