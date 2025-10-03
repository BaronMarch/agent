# Backend Spec: 联系信息（ContactInfo）

涵盖 `ContactInfoViewSet` 与 `ContactInfoSerializer` 的契约。

## 数据模型（Model）
- `ContactInfo`：
  - `contact_type: 'address'|'phone'|'email'|'social'|'business_hours'`
  - `label_zh/en/de/ru`
  - `value_zh/en/de/ru`
  - `icon`（前端图标类名，例如 `el-icon-location`）
  - `order`
  - `is_active`
  - `created_at, updated_at`

## 端点（Endpoints）
- 列表：`GET /api/contact-info/` → 仅 `is_active=true`，按 `order, created_at`
- 详情：`GET /api/contact-info/:id/`
- 创建/更新/删除：按权限策略（当前 `AllowAny`，建议仅管理员）

## 使用建议（Usage）
- 前端 `Contact.vue` 根据 `contact_type` 分区渲染：
  - address → 地址列表
  - phone/email → 可点击的电话/邮件链接
  - social → 社交媒体条目（图标 + 链接）
  - business_hours → 营业时间表

## 验收标准（Acceptance Criteria）
- 列表返回有效条目且排序正确
- 多语言字段可供前端按 `locale` 选择展示

## 测试（Tests）
- 过滤与排序
- 多语言字段完整性
