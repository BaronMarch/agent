# Backend Spec: 留言（Messages）

涵盖 `MessageViewSet` 与 `UserMessageViewSet` 的接口契约、验证与批量导出。

## 数据模型（Model）
- `Message`：`id,name,email,phone?,company?,subject?,content,status(pending|approved|rejected),is_read,is_important,ip_address,created_at,user?,submitted_by?,approved_by?,reviewed_at?,published_at?,archived_at?,reject_reason?`

## 序列化（Serializers）
- `MessageSerializer`
  - 只读：`status, ip_address, created_at`
  - 验证：
    - `name`：`strip` 后长度 ≥2，≤100
    - `email`：必填，包含 `@` 与 `.`，存储为小写
    - `phone`：可选，但若提供则保留数字并限制 8~15 位
    - `company`：可选，最大 200 字符
    - `content`：当前仅 `strip`，业务侧垃圾检测暂未启用（保持文档说明）
- `UserMessageSerializer`
  - 只读：`status, ip_address, created_at`

## 端点（Endpoints）
- 公共留言（无需登录创建）：`/api/messages/`
  - `POST /`：创建留言
  - `GET /`：列表（管理用途，当前权限 AllowAny，后续建议加权限）
  - `GET /:id/`、`PATCH /:id/`、`DELETE /:id/`
- 用户留言（需登录，仅可读自身）：`/api/user-messages/`
  - `GET /`：获取本人留言列表，按 `created_at` 降序
  - `GET /unread_count/`：未读数量 `{ count: number }`
- 批量导出：`GET /api/messages/export_messages/?status=&start_date=&end_date=` → 返回 xlsx 附件

## 创建留言（Create Message）
请求：
```http
POST /api/messages/
Content-Type: application/json
```
```json
{
  "name": "张三",
  "email": "zhangsan@example.com",
  "phone": "13800138000",
  "company": "示例公司",
  "content": "请联系我"
}
```
响应：`201 Created`，返回 `Message` 对象；自动填充 `ip_address`，登录态下填充 `user`。审批字段默认为 `pending` 且未设置审核人员。

## 频率限制（Rate Limiting）
- 开关：`settings.ENABLE_RATE_LIMITING` 控制；当前默认关闭。
- 策略：开启时同一 `IP` 5 分钟最多 3 次；关闭时不会返回限速错误。
- 错误提示：启用时根据 `Accept-Language` 返回本地化内容（zh/en/de/ru）。
- 配置方法：在 `.env` 中设置 `ENABLE_RATE_LIMITING=true` 并重启服务；单元测试通过 `@override_settings(ENABLE_RATE_LIMITING=True)` 覆盖。
- 验证记录（2025-10-10 21:00 UTC+08:00）：
  - 命令：
    ```bash
    ENABLE_RATE_LIMITING=True .venv/bin/python manage.py test cms.tests.test_messages_api
    ```
  - 终端输出节选：
    ```text
    Found 9 test(s).
    Creating test database for alias 'default'...
    System check identified no issues (0 silenced).
    .........
    Ran 9 tests in 0.021s

    OK
    ```
  - 说明：启用限速时所有断言通过，错误提示与文档描述一致；测试数据库使用 SQLite。

## 验收标准（Acceptance Criteria）
- 未登录可创建留言，登录后自动关联 `user`
- 频率限制启用时，超过配额返回本地化错误文案
- `export_messages` 可按 `status/start_date/end_date` 过滤，并正确导出 Excel（含列宽调整）

## 测试用例（Test Cases）
- 创建留言字段校验（最短、最长、邮箱、电话）
- 频率限制：在 `ENABLE_RATE_LIMITING=True` 时同 IP 连续 4 次提交，第 4 次返回错误；默认配置需显式打开测试开关
- 用户留言列表只包含本人数据；`unread_count` 正确
- 导出：过滤条件与文件可打开性
