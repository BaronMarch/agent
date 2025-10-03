# 备份与恢复（Backup & Restore）

## 策略（Strategy）
- 每日全量、小时增量
- 异地/跨区域保存

## PostgreSQL 示例（Examples）
- 备份：`pg_dump -Fc -h <host> -U <user> -d <db> -f backup.dump`
- 恢复：`pg_restore -c -h <host> -U <user> -d <db> backup.dump`

## 验证（Validation）
- 定期恢复演练（DR Drill）
