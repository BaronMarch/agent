# 数据库指南（Database Guide）

- 本地（Local Dev）：SQLite（`db.sqlite3`）
- 生产（Production）：PostgreSQL（推荐）

## 设计（Design）
- 多语言（i18n）数据：可采用 JSON 字段（PostgreSQL JSONB）或“主表 + 翻译表”模式。
- 索引（Indexes）：基于查询模式创建组合索引，注意选择性与写入成本。

## 迁移（Migrations）
- 生成：`python backend/manage.py makemigrations`
- 执行：`python backend/manage.py migrate`

## 初始化（Initialization）
- 超级用户（Admin）：`python backend/manage.py createsuperuser`
- 种子数据（Seed）：根据实际需要在自定义命令或迁移中注入

## 备份与恢复（Backup & Restore）
- PostgreSQL：使用 `pg_dump` 与 `pg_restore`
- 策略：每日全量，小时增量（详见 PLAYBOOKS/backup-restore.md）

## 相关文档（Related Docs）
- [ARCHITECTURE.md](./ARCHITECTURE.md)
- [BACKEND.md](./BACKEND.md)
- [I18N.md](./I18N.md)
- [PLAYBOOKS/backup-restore.md](./PLAYBOOKS/backup-restore.md)
